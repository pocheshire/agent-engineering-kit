# Releasing

## Local candidate

Use a reviewed, clean checkout of the exact candidate. Keep VERSION, core
VERSION, skill metadata, versioned plugin and marketplace entries, and the
changelog in sync. Run `python3 -IB scripts/validate.py` on that checkout and on
the extracted ZIP. Verify the archive inventory, hashes, licenses and privacy.
Keep raw trial records and private material outside the package.

Record the exact revision, archive hash and independently reviewed result.
Report offline portable checks, installation and migration, Codex CLI activation,
behavioral evidence and pilot commands against their tested versions. Record
Desktop app server, Desktop UI, human feedback, server CI and catalog evidence
as separate results. Review [compatibility](compatibility.md) before migration.

Once a candidate is fixed, any change to the packaged bytes uses the next
candidate version. Repeat validation, installation and version checks. Carry an
earlier observation forward only when its relevant components and conditions
are proven equivalent and the result does not depend on the version label.
Rerun affected checks. The owner decides when the local candidate can become a
stable release.

## Public release

1. Update VERSION, core/VERSION, adapter manifests and CHANGELOG.md together.
2. Run `python3 scripts/validate.py`, independent review and appropriate host and
   behavioral probes. Record categories and limitations in validation.md.
3. The release gate and ZIP builder use the same tracked-file inventory. The gate
   also scans eligible untracked files for privacy and link issues. Both reject
   tracked files under reserved local/generated paths such as `.scratch/` and
   `dist/`; do not force-add these paths to a release. Review the full publication
   file set and Git history for secrets, personal paths, private evidence and
   provenance. Do not publish unlicensed source.
4. With publication authority, push the reviewed commit to a release branch
   and check that GitHub Actions passes for that exact SHA. Verify the current
   main tip before fast-forwarding it to the qualified commit. Confirm the
   resulting remote SHA and its GitHub Actions result.
5. Create the matching `v<version>` tag. The verified ZIP and SHA256SUMS
   come from `python3 scripts/package_release.py` run on the exact checkout.
   Attach both files to a GitHub Release. Use prerelease status whenever stable
   acceptance is incomplete. Verify the tag commit, asset hashes and public
   file URLs.

The package script includes tracked files only. It does not upload or publish.
Directory submissions require a separate owner account/review and must never be
inferred from GitHub publication or a working repository marketplace.
