# Agent Engineering Kit privacy policy

Last updated December 9, 2026.

This policy covers the Agent Engineering Kit (AEK) and its project support
channels.

## Project data

AEK helps an agent set up, audit, and maintain a software project. For a task
you authorize, the agent may use project instructions, source files,
configuration, and test results. These files may contain names, usernames, or
other information already in your project. The agent uses that context to
understand your rules and carry out the task.

AEK's bundled tools run locally. The installer stores the kit version, file
hashes, and installation settings in the project. A linked installation also
stores a relative path to the runtime. Project settings and adaptation notes
are kept in user-owned files. Optional evaluation tools read the files or
rollouts you select and produce local evidence, such as file hashes, session
identifiers, or tool usage counts. AEK does not send this information to the
project maintainers and has no telemetry, credential collection, or hosted
processing service. [Rollout observation](docs/codex-observation.md) ·
[Evaluator disclosure](docs/evaluation-isolation.md)

## Host and other services

When you use AEK through an AI host, that host may process your prompts and any
project context it receives for the task. The host's privacy policy and your
account or organization settings govern its processing and retention.
Marketplaces handle distribution under their own privacy policies. External
services receive the information you authorize the host to share.
[OpenAI privacy policy](https://openai.com/policies/privacy-policy/)

## Retention and controls

Local project files and settings stay in your workspace. Evaluation files stay
in the local locations you select. You or your administrator can remove these
files and records. Use the host's permissions to limit project access and its
settings to manage chat history or remove the plugin. The documented uninstall
command removes unchanged managed files and preserves your own adaptations.
[Removal instructions](docs/installation.md)

## Support and privacy questions

If you contact the project on GitHub, maintainers can see the account name and
information you include. They use it to answer your request and investigate
the reported problem. Public issues are visible to other users and the public
as part of the issue history. GitHub hosts the records and applies its own
retention rules. Edit your submission or ask the maintainers for help removing
information. Keep private project information out of public issues. For a
sensitive report, ask for a private channel without sharing the details
publicly. [GitHub Issues](https://github.com/pocheshire/agent-engineering-kit/issues)
· [Security reporting](SECURITY.md) ·
[GitHub privacy statement](https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement)
