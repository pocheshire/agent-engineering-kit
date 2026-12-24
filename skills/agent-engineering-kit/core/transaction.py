"""Local, recoverable AEK writes. Run only from a complete, trusted kit."""

import base64
from contextlib import contextmanager
import errno
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
from uuid import uuid4


LOCK_ID = b"AEK transaction lock v1\n"
PROJECT_JOURNAL = ".aek-transaction"
SKILL_JOURNAL = ".aek-skill-transaction"


class TransactionError(Exception):
    pass


def present(path):
    return path.exists() or path.is_symlink()


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def ordinary_mode(path):
    return stat.S_IMODE(path.stat().st_mode) & 0o777 if os.name == "posix" else None


def valid_mode(value):
    return value is None or type(value) is int and 0 <= value <= 0o777


def target_identity(path, anchor, linked=False):
    item = anchor.stat()
    relative = os.path.normcase(os.path.relpath(path.resolve(), anchor.resolve()))
    if linked:
        # A cold linked restore may put the journal above a missing directory.
        # FileTransaction verifies the created directory's physical identity
        # separately once it exists, including on case-sensitive filesystems.
        relative = relative.casefold()
    return sha256(os.fsencode(f"{item.st_dev}:{item.st_ino}:{relative}"))


def directory_identity(path):
    if not existing_parent(path):
        return None
    item = path.stat()
    return [item.st_dev, item.st_ino]


def read_file(path):
    if path.is_symlink():
        raise TransactionError("Symlink in transaction path: " + str(path))
    if not path.exists():
        return None
    if not path.is_file():
        raise TransactionError("Expected a regular file: " + str(path))
    return path.read_bytes()


def windows_open_handle(kernel, path, access, disposition, flags):
    import ctypes
    from ctypes import wintypes

    open_file = kernel.CreateFileW
    open_file.argtypes = (wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID,
                          wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE)
    open_file.restype = wintypes.HANDLE
    # Share read, write and deletion. The caller verifies the object's identity.
    handle = open_file(str(path), access, 7, None, disposition, flags, None)
    if handle == wintypes.HANDLE(-1).value:
        raise ctypes.WinError(ctypes.get_last_error())
    return handle


def windows_close_handle(kernel, handle):
    from ctypes import wintypes

    close = kernel.CloseHandle
    close.argtypes = (wintypes.HANDLE,)
    close.restype = wintypes.BOOL
    close(handle)


def open_lock(path, create, read_only=False):
    if os.name != "nt":
        flags = (os.O_RDONLY if read_only else os.O_RDWR) | getattr(os, "O_NOFOLLOW", 0)
        flags |= getattr(os, "O_NONBLOCK", 0)
        if create:
            flags |= os.O_CREAT | os.O_EXCL
        return os.open(path, flags, 0o600)

    import ctypes
    import msvcrt

    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    access = 0x80000000 if read_only else 0xC0000000
    handle = windows_open_handle(kernel, path, access, 1 if create else 3, 0x00200080)
    try:
        return msvcrt.open_osfhandle(handle, (os.O_RDONLY if read_only else os.O_RDWR) | os.O_BINARY)
    except Exception:
        windows_close_handle(kernel, handle)
        raise


def lock_descriptor(fd):
    if os.name == "nt":
        import msvcrt

        msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
    else:
        import fcntl

        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)


def matching_descriptor(fd, path):
    try:
        current = path.lstat()
    except FileNotFoundError:
        return False
    return stat.S_ISREG(current.st_mode) and os.path.samestat(os.fstat(fd), current)


@contextmanager
def writer(journal, recovering=False):
    """Lock a physical destination. The OS releases ownership on process death."""
    path = journal.with_name(journal.name + ".lock")
    if path.is_symlink() or present(path) and not path.is_file():
        raise TransactionError("Unrecognized transaction lock: " + str(path))
    try:
        fd = open_lock(path, create=True)
        created = True
    except FileExistsError:
        fd = open_lock(path, create=False)
        created = False
    owned = False
    try:
        try:
            lock_descriptor(fd)
        except OSError as exc:
            if exc.errno not in (errno.EACCES, errno.EAGAIN, errno.EDEADLK):
                raise
            raise TransactionError("AEK transaction is busy: " + str(journal)) from exc
        if not matching_descriptor(fd, path):
            raise TransactionError("AEK transaction lock changed while opening; retry")
        if created:
            os.write(fd, LOCK_ID)
        else:
            identity = os.read(fd, len(LOCK_ID) + 1)
            if identity != LOCK_ID and not (recovering and not identity and not present(journal)):
                raise TransactionError("Unrecognized transaction lock; preserve it: " + str(path))
        owned = True
        yield
    finally:
        try:
            if owned and (created or not present(journal)) and matching_descriptor(fd, path):
                path.unlink()
        finally:
            os.close(fd)


@contextmanager
def hold_windows_pin(project):
    # MoveFileExW cannot replace an open destination, even with delete
    # sharing. Use a host-wide mutex keyed to the directory, not the pin file.
    import ctypes
    from ctypes import wintypes

    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    drive_type = kernel.GetDriveTypeW
    drive_type.argtypes = (wintypes.LPCWSTR,)
    drive_type.restype = wintypes.UINT
    # Removable, fixed, optical and RAM volumes share this host's namespace.
    if drive_type(project.anchor) not in (2, 3, 5, 6):
        raise TransactionError("Windows pin locking requires a known local project volume: " + str(project))

    identity = windows_directory_id(kernel, project)
    name = "Global\\AEKProjectPin-" + sha256(identity)
    create = kernel.CreateMutexW
    create.argtypes = (wintypes.LPVOID, wintypes.BOOL, wintypes.LPCWSTR)
    create.restype = wintypes.HANDLE
    wait = kernel.WaitForSingleObject
    wait.argtypes = (wintypes.HANDLE, wintypes.DWORD)
    wait.restype = wintypes.DWORD
    release = kernel.ReleaseMutex
    release.argtypes = (wintypes.HANDLE,)
    release.restype = wintypes.BOOL
    handle = create(None, False, name)
    if not handle:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        result = wait(handle, 0)
        if result == 0x102:  # WAIT_TIMEOUT
            raise TransactionError("Installed pin is busy: " + str(project))
        if result == 0xFFFFFFFF:  # WAIT_FAILED
            raise ctypes.WinError(ctypes.get_last_error())
        if result not in (0, 0x80):  # WAIT_OBJECT_0 or WAIT_ABANDONED
            raise TransactionError("Unexpected result from Windows pin locking: " + str(result))
        try:
            if windows_directory_id(kernel, project) != identity:
                raise TransactionError("Project directory changed while acquiring the pin lock; retry")
            yield
        finally:
            if not release(handle):
                raise ctypes.WinError(ctypes.get_last_error())
    finally:
        windows_close_handle(kernel, handle)


def windows_directory_id(kernel, project):
    import ctypes
    from ctypes import wintypes

    class FileIdInfo(ctypes.Structure):
        _fields_ = (("volume", ctypes.c_uint64), ("file_id", ctypes.c_ubyte * 16))

    query = kernel.GetFileInformationByHandleEx
    query.argtypes = (wintypes.HANDLE, ctypes.c_int, wintypes.LPVOID, wintypes.DWORD)
    query.restype = wintypes.BOOL
    # FILE_READ_ATTRIBUTES, OPEN_EXISTING, FILE_FLAG_BACKUP_SEMANTICS
    handle = windows_open_handle(kernel, project, 0x80, 3, 0x02000000)
    try:
        info = FileIdInfo()
        if not query(handle, 18, ctypes.byref(info), ctypes.sizeof(info)):  # FileIdInfo
            raise ctypes.WinError(ctypes.get_last_error())
        if not info.volume or not any(info.file_id):
            raise TransactionError("Cannot identify the Windows project directory: " + str(project))
        return info.volume.to_bytes(8, "little") + bytes(info.file_id)
    finally:
        windows_close_handle(kernel, handle)


@contextmanager
def hold_pin(path):
    """Keep cooperating project writers from changing a linked repair's pin."""
    if path.is_symlink() or not path.is_file():
        raise TransactionError("Installed pin is unavailable; preserve the linked source")
    if os.name == "nt":
        with hold_windows_pin(path.parent.parent):
            yield
        return
    fd = open_lock(path, create=False, read_only=True)
    try:
        try:
            lock_descriptor(fd)
        except OSError as exc:
            if exc.errno not in (errno.EACCES, errno.EAGAIN, errno.EDEADLK):
                raise
            raise TransactionError("Installed pin is busy: " + str(path)) from exc
        if not matching_descriptor(fd, path):
            raise TransactionError("Installed pin changed while opening; retry")
        yield
    finally:
        os.close(fd)


def project_journal(root):
    return root / PROJECT_JOURNAL


def skill_journal(target):
    return target.parent / SKILL_JOURNAL


def linked_journal(target):
    # An intact linked source owns its own marker. When creation also needs
    # missing directories, look for the exact corresponding ancestor marker.
    key = sha256(os.fsencode(str(target).casefold()))[:24]
    ancestors = [parent / (".aek-linked-" + key) for parent in target.parents]
    active = [path for path in [project_journal(target), *ancestors]
              if present(path) or present(path.with_name(path.name + ".lock"))]
    if len(active) > 1:
        raise TransactionError("Multiple transaction records for the linked destination; preserve them")
    if active:
        return active[0]
    if target.is_dir():
        return project_journal(target)
    return next(path for path in ancestors if path.parent.is_dir())


def require_clear(journal, recovery):
    if present(journal):
        raise TransactionError("Unfinished AEK transaction at " + str(journal) + "; use " + recovery)


class Journal:
    def __init__(self, path, target, kind, binding=None):
        self.path = path
        self.target = target
        self.kind = kind
        self.binding = binding
        self.identity = target_identity(target, path.parent, kind == "linked")
        self.record = path / "record.json"
        self.next_record = path / "record.next"

    def check_identity(self):
        if target_identity(self.target, self.path.parent, self.kind == "linked") != self.identity:
            raise TransactionError("Transaction destination changed; preserve the journal")

    def begin(self):
        self.check_identity()
        try:
            self.path.mkdir(mode=0o700)
        except KeyboardInterrupt:
            # At this boundary no managed bytes have changed. An empty
            # directory created by this call can be retired without recovery.
            if self.path.is_dir() and not self.path.is_symlink() and not any(self.path.iterdir()):
                self.path.rmdir()
            raise

    def save(self, data, phase):
        self.check_identity()
        record = {"schema": 1, "kind": self.kind, "target": self.identity,
                  "binding": self.binding,
                  "phase": phase, **data}
        if present(self.next_record):
            read_file(self.next_record)
            self.next_record.unlink()
        with self.next_record.open("xb") as file:
            file.write(json.dumps(record, sort_keys=True).encode("utf-8"))
            file.flush()
            os.fsync(file.fileno())
        os.replace(self.next_record, self.record)

    def load(self, extra=(), staged=()):
        self.check_identity()
        if self.path.is_symlink() or not self.path.is_dir():
            raise TransactionError("Unrecognized transaction directory; preserve it: " + str(self.path))
        if any(path.name not in {"record.json", "record.next", *extra} for path in self.path.iterdir()):
            raise TransactionError("Unrecognized transaction contents; preserve the journal")
        raw = read_file(self.record)
        if raw is None:
            if any(path.name not in {"record.next", *staged} for path in self.path.iterdir()):
                raise TransactionError("Incomplete transaction record; preserve the journal")
            read_file(self.next_record)
            return None
        try:
            record = json.loads(raw, object_pairs_hook=unique_pairs)
        except (ValueError, UnicodeError) as exc:
            raise TransactionError("Unreadable transaction record; preserve the journal") from exc
        if (not isinstance(record, dict) or type(record.get("schema")) is not int or record["schema"] != 1
                or record.get("kind") != self.kind
                or record.get("target") != self.identity
                or record.get("binding") != self.binding
                or record.get("phase") not in ("prepared", "committed")):
            raise TransactionError("Unknown transaction identity, schema or phase; preserve the journal")
        return record

    def finish(self):
        self.check_identity()
        for path in (self.next_record, self.record):
            if read_file(path) is not None:
                path.unlink()
        self.path.rmdir()


def unique_pairs(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError("Duplicate JSON key")
        result[key] = value
    return result


def atomic_write(path, data, mode, temporary):
    fd = os.open(temporary, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    with os.fdopen(fd, "wb") as file:
        file.write(data)
    if mode is not None:
        os.chmod(temporary, mode)
    os.replace(temporary, path)


def file_snapshot(path):
    data = read_file(path)
    return None if data is None else [sha256(data), ordinary_mode(path)]


def valid_hash(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def entry_snapshot(entry):
    return None if entry is None else [sha256(entry[0]), entry[1]]


def existing_parent(path):
    if path.is_symlink() or present(path) and not path.is_dir():
        raise TransactionError("Expected a transaction directory: " + str(path))
    return path.is_dir()


class FileTransaction:
    def __init__(self, journal, managed_path, write=atomic_write):
        self.journal = journal
        self.managed_path = managed_path
        self.write = write

    def temporary(self, path, token):
        return path.parent / (".aek-write-" + token + "-" + sha256(os.fsencode(path.name))[:16])

    def prepare(self, changes, expected=None):
        changes_to_write = {}
        created_dirs = set()
        for name, data in changes.items():
            path = self.managed_path(name)
            original = read_file(path)
            if expected is not None and original != expected[name]:
                raise TransactionError("Managed file changed after preflight: " + name)
            if data == original:
                continue
            mode = None if original is None else ordinary_mode(path)
            changes_to_write[name] = (
                None if original is None else [base64.b64encode(original).decode("ascii"), mode],
                None if data is None else [sha256(data), mode if original is not None else ordinary_new_mode()],
            )
            parent = path.parent
            while not existing_parent(parent):
                created_dirs.add(parent)
                parent = parent.parent
        root = self.journal.target
        identity = directory_identity(root)
        return {"files": changes_to_write, "order": list(changes_to_write),
                "directories": [str(path) for path in sorted(created_dirs)],
                "root": str(root), "root_id": identity, "root_was_missing": identity is None,
                "token": uuid4().hex}

    def check_root(self, record, recovering=False):
        target = self.journal.target
        if (not isinstance(record.get("root"), str) or type(record.get("root_was_missing")) is not bool
                or record["root"].casefold() != str(target).casefold()):
            raise TransactionError("Invalid file transaction root")
        original = Path(record["root"])
        expected = record.get("root_id")
        if expected is not None and (not isinstance(expected, list) or len(expected) != 2
                                     or any(type(value) is not int or value < 0 for value in expected)):
            raise TransactionError("Invalid physical directory in transaction record")
        current = directory_identity(target)
        if original != target and directory_identity(original) != current:
            raise TransactionError("Linked pathname names a different physical directory; preserve the journal")
        if current == expected:
            return
        if recovering and record["root_was_missing"] and record["phase"] == "prepared":
            # A crash can happen while creating the root, before any file is
            # written, or after rollback has removed it. The caller verifies
            # all bytes and planned directory contents before removing it.
            if expected is None or current is None:
                return
        raise TransactionError("Physical transaction directory changed; preserve the journal")

    def recovery_directory(self, path, original):
        target = self.journal.target
        if target == original:
            return path
        if original in path.parents or path == original:
            return target / path.relative_to(original)
        if path in original.parents:
            return target.parents[list(original.parents).index(path)]
        raise TransactionError("Unrecognized directory in transaction record")

    def apply(self, changes, validate=None, expected=None):
        payload = self.prepare(changes, expected)
        if not payload["files"]:
            return []
        token = payload["token"]
        for name in payload["files"]:
            if present(self.temporary(self.managed_path(name), token)):
                raise TransactionError("Unexpected temporary file; preserve it")
        prepared = False
        begun = False
        try:
            self.journal.begin()
            begun = True
            self.journal.save(payload, "prepared")
            prepared = True
            for name in payload["files"]:
                self.journal.check_identity()
                self.check_root(payload)
                if validate is not None:
                    validate()
                path = self.managed_path(name)
                original, expected = self.entry(name, payload["files"][name])
                if file_snapshot(path) != entry_snapshot(original):
                    raise TransactionError("Managed file changed during transaction: " + name)
                if expected is None:
                    path.unlink()
                else:
                    if payload["root_id"] is None:
                        root = self.journal.target
                        root.parent.mkdir(parents=True, exist_ok=True)
                        root.mkdir()
                        payload["root_id"] = directory_identity(root)
                        self.journal.save(payload, "prepared")
                    path.parent.mkdir(parents=True, exist_ok=True)
                    self.write(path, changes[name], expected[1], self.temporary(path, token))
            self.check_root(payload)
            for name, (_, expected) in payload["files"].items():
                if file_snapshot(self.managed_path(name)) != expected:
                    raise TransactionError("Managed file changed before commit: " + name)
            if validate is not None:
                validate()
            self.journal.save(payload, "committed")
        except (Exception, KeyboardInterrupt):
            if begun and (prepared or present(self.journal.record)):
                self.recover()
            elif begun:
                self.journal.finish()
            raise
        self.journal.finish()
        return list(payload["files"])

    def entry(self, name, pair):
        if not isinstance(pair, (list, tuple)) or len(pair) != 2:
            raise TransactionError("Invalid snapshot in transaction record: " + name)
        before, after = pair
        for entry in pair:
            if entry is not None and (not isinstance(entry, (list, tuple)) or len(entry) != 2
                                      or not valid_mode(entry[1]) or not isinstance(entry[0], str)):
                raise TransactionError("Invalid snapshot in transaction record: " + name)
        if before is not None:
            try:
                before = [base64.b64decode(before[0], validate=True), before[1]]
            except ValueError as exc:
                raise TransactionError("Invalid original bytes in transaction record: " + name) from exc
        if after is not None and not valid_hash(after[0]):
            raise TransactionError("Invalid committed hash in transaction record: " + name)
        return before, after

    def recover(self, validate=None):
        if validate is not None:
            validate()
        record = self.journal.load()
        if record is None:
            self.journal.finish()
            return "rolled_back"
        token, files, raw_dirs = record.get("token"), record.get("files"), record.get("directories")
        order = record.get("order")
        if (not isinstance(token, str) or re.fullmatch(r"[0-9a-f]{32}", token) is None
                or not isinstance(files, dict) or not files or not isinstance(raw_dirs, list)
                or any(not isinstance(path, str) for path in raw_dirs)
                or not isinstance(order, list) or any(not isinstance(path, str) for path in order)
                or len(order) != len(files) or set(order) != set(files)):
            raise TransactionError("Invalid file transaction record")
        self.check_root(record, recovering=True)
        original = Path(record["root"])
        committed = record["phase"] == "committed"
        entries = {}
        for name in order:
            path = self.managed_path(name)
            before, after = self.entry(name, files[name])
            current = file_snapshot(path)
            if committed:
                allowed = (after,)
            elif record["root_id"] is None:
                allowed = (entry_snapshot(before),)
            else:
                allowed = (after, entry_snapshot(before))
            if current not in allowed:
                raise TransactionError("Managed file changed outside the transaction; preserve it: " + name)
            temporary = self.temporary(path, token)
            if present(temporary):
                read_file(temporary)
            entries[path] = (before, current, temporary)
        allowed_dirs = {parent for path in entries for parent in path.parents
                        if self.journal.path.parent in parent.parents}
        directories = {self.recovery_directory(Path(path), original) for path in raw_dirs}
        if len(directories) != len(raw_dirs) or not directories <= allowed_dirs:
            raise TransactionError("Unrecognized directory in transaction record")
        known_children = set(entries) | directories | {entry[2] for entry in entries.values()}
        for directory in directories:
            if existing_parent(directory) and any(not known_path(child, known_children)
                                                   for child in directory.iterdir()):
                raise TransactionError("New transaction directory contains owner files; preserve it: " + str(directory))
        for path, (before, current, temporary) in reversed(entries.items()):
            self.journal.check_identity()
            self.check_root(record, recovering=True)
            if validate is not None:
                validate()
            if file_snapshot(path) != current:
                raise TransactionError("Managed file changed during rollback; preserve it: " + str(path))
            temporary.unlink(missing_ok=True)
            if not committed and current != entry_snapshot(before):
                if before is None:
                    path.unlink()
                else:
                    path.parent.mkdir(parents=True, exist_ok=True)
                    self.write(path, before[0], before[1], temporary)
        if not committed:
            for path, (before, _, _) in entries.items():
                if file_snapshot(path) != entry_snapshot(before):
                    raise TransactionError("Rollback could not be verified; preserve the journal: " + str(path))
            for directory in sorted(directories, key=lambda path: len(path.parts), reverse=True):
                if existing_parent(directory):
                    directory.rmdir()
        if validate is not None:
            validate()
        self.journal.finish()
        return "committed" if committed else "rolled_back"


def known_path(path, names):
    if path in names:
        return True
    return any(str(path).casefold() == str(name).casefold() and not path.is_symlink()
               and name.exists() and path.samefile(name) for name in names)


def ordinary_new_mode():
    # Files are replaced by private staging files on POSIX.
    return 0o600 if os.name == "posix" else None


def tree_snapshot(root):
    if not existing_parent(root):
        return None
    result = {".": ordinary_mode(root)}
    for path in sorted(root.rglob("*")):
        name = path.relative_to(root).as_posix()
        if path.is_symlink():
            raise TransactionError("Symlink in skill transaction: " + name)
        result[name] = ordinary_mode(path) if path.is_dir() else file_snapshot(path)
    return result


def require_cleanup_access(root, copied_source=False):
    for path in (root, *root.rglob("*")):
        relative = path.relative_to(root)
        if copied_source and ("__pycache__" in relative.parts or relative.suffix == ".pyc"):
            continue
        if path.is_symlink():
            raise TransactionError("Symlink in skill transaction: " + str(path))
        if os.name == "posix" and path.is_dir():
            if copied_source:
                # copytree preserves directory modes. The copy belongs to the installer.
                writable = ordinary_mode(path) & 0o300 == 0o300
            else:
                writable = os.access(path, os.W_OK | os.X_OK)
            if not writable:
                raise TransactionError("Skill cleanup requires write and search access to directory: " + str(path))
        elif os.name == "nt" and path.is_file():
            if path.stat().st_file_attributes & stat.FILE_ATTRIBUTE_READONLY:
                raise TransactionError("Skill cleanup requires clearing the read-only attribute on: " + str(path))


def same_cleanup_entry(before, after, allow_owner_write):
    if before == after:
        return True
    # On POSIX, only directory entries contain an integer mode without a byte hash.
    return (allow_owner_write and type(before) is int and type(after) is int
            and after == before | stat.S_IWUSR)


class SkillTransaction:
    def __init__(self, journal):
        self.journal = journal
        self.previous = journal.path / "previous"
        self.bundle = journal.path / "bundle"
        self.retired = journal.path / "retired"

    def apply(self, stage, before, before_id):
        target = self.journal.target
        if before is not None:
            require_cleanup_access(target)
        begun = False
        try:
            self.journal.begin()
            begun = True
            if stage is not None:
                stage(self.bundle)
                require_cleanup_access(self.bundle)
            if tree_snapshot(target) != before or directory_identity(target) != before_id:
                raise TransactionError("Installed skill changed during staging; preserve the current files")
            after = tree_snapshot(self.bundle)
            after_id = directory_identity(self.bundle)
            payload = {"before": before, "after": after, "before_id": before_id, "after_id": after_id}
            self.journal.save(payload, "prepared")
            if before is not None:
                target.rename(self.previous)
                if tree_snapshot(self.previous) != before or directory_identity(self.previous) != before_id:
                    raise TransactionError("Original skill changed at the move boundary; preserve the backup")
            if after is not None:
                if present(target):
                    raise TransactionError("Skill destination appeared during staging; preserve the backup")
                self.bundle.rename(target)
            if tree_snapshot(target) != after or directory_identity(target) != after_id:
                raise TransactionError("Installed skill differs from the staged bundle")
            self.journal.save(payload, "committed")
        except (Exception, KeyboardInterrupt):
            if begun and present(self.journal.record):
                self.recover()
            elif begun:
                if present(self.bundle):
                    shutil.rmtree(self.bundle)
                self.journal.finish()
            raise
        self.recover()

    def recover(self, allow_backup_permission_repair=False):
        record = self.journal.load(("previous", "bundle", "retired"), staged=("bundle",))
        if record is None:
            if tree_snapshot(self.bundle) is not None:
                shutil.rmtree(self.bundle)
            self.journal.finish()
            return "rolled_back"
        if not {"before", "after", "before_id", "after_id"} <= record.keys():
            raise TransactionError("Invalid skill transaction record")
        before, after = record["before"], record["after"]
        before_id, after_id = record["before_id"], record["after_id"]
        target = self.journal.target
        current, previous = tree_snapshot(target), tree_snapshot(self.previous)
        current_id = directory_identity(target)
        is_before = current == before and current_id == before_id
        is_after = current == after and current_id == after_id
        committed = record["phase"] == "committed"
        if committed:
            if not is_after:
                raise TransactionError("Committed skill changed outside the transaction; preserve the backup")
        elif previous is not None:
            if previous != before or directory_identity(self.previous) != before_id or (current is not None and not is_after):
                raise TransactionError("Ambiguous skill rollback; preserve the existing skill and backup")
        elif not is_before and (before is not None or not is_after):
            raise TransactionError("Original skill is unavailable or changed; preserve the journal")
        for path, expected, identity in ((self.previous, before, before_id), (self.bundle, after, after_id),
                                         (self.retired, after, after_id)):
            remaining = tree_snapshot(path)
            allow_owner_write = (allow_backup_permission_repair and committed
                                 and path == self.previous and os.name == "posix")
            if remaining is not None and (not isinstance(expected, dict)
                                          or directory_identity(path) != identity
                                          or any(name not in expected
                                                 or not same_cleanup_entry(expected[name], data, allow_owner_write)
                                                 for name, data in remaining.items())):
                raise TransactionError("Skill transaction data changed; preserve it: " + str(path))
        if not committed:
            if not is_before or previous is not None:
                if current is not None:
                    if present(self.retired):
                        raise TransactionError("Ambiguous retired directory; preserve the skill")
                    if tree_snapshot(target) != current or directory_identity(target) != current_id:
                        raise TransactionError("Skill changed during rollback; preserve the backup")
                    target.rename(self.retired)
                    if tree_snapshot(self.retired) != current or directory_identity(self.retired) != current_id:
                        raise TransactionError("Skill changed at the rollback boundary; preserve both copies")
                if previous is not None:
                    if (present(target) or tree_snapshot(self.previous) != before
                            or directory_identity(self.previous) != before_id):
                        raise TransactionError("Skill or backup changed during rollback; preserve both copies")
                    self.previous.rename(target)
            if tree_snapshot(target) != before or directory_identity(target) != before_id:
                raise TransactionError("Skill rollback could not be verified; preserve the journal")
        cleanup = [path for path in (self.previous, self.bundle, self.retired) if present(path)]
        for path in cleanup:
            require_cleanup_access(path)
        for path in cleanup:
            shutil.rmtree(path)
        self.journal.finish()
        return "committed" if committed else "rolled_back"
