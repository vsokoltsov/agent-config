# Shared Coding Guidelines

[![Claude Code supported](https://img.shields.io/badge/Claude%20Code-supported-B85C38)](https://code.claude.com/docs/en/overview)
[![Codex supported](https://img.shields.io/badge/Codex-supported-5457A6)](https://github.com/openai/codex)
[![Skills managed with Skillfile](https://img.shields.io/badge/skills-Skillfile-257A73)](https://github.com/eljulians/skillfile)
[![Installer requires Python 3.10 or later](https://img.shields.io/badge/Python-3.10%2B-306998)](#install)

![Four robots with badges for OpenAI, Claude, OpenCode, and Cursor/Grok Build share skill cards in a sunlit workshop.](assets/cover.webp)

This repository supplies global coding guidelines and language guidelines for
Claude Code and Codex.

## Install

Keep the checkout at a path that you can use for all projects. The installer
uses absolute symbolic links to this checkout. On macOS or Linux, use
Python 3.10 or later with PyYAML. If the Python environment does not have
PyYAML, install it with `python3 -m pip install PyYAML`.
`./install.sh` runs `python3 install.py` with the same options.

Run the installer from the checkout.

```sh
./install.sh
```

| Source | Claude Code | Codex |
|---|---|---|
| `AGENTS.md` | `~/.claude/CLAUDE.md` (link) | `~/.codex/AGENTS.md` (link) |
| `languages/<name>/SKILL.md` | `~/.claude/rules/<name>.md` (generated) | `~/.agents/skills/<name>/` (link to folder) |
| `skills/<name>/` | `~/.claude/skills/<name>/` (link) | `~/.agents/skills/<name>/` (link) |

The installer uses the default paths under `$HOME`. It saves each item it
replaces under `~/.agent-config/backup-*/` and prints the backup path. It
moves an old rule such as `go.md` to the backup only if its contents match
the generated rule. If the contents differ, compare the two rules before you
remove the old rule. Other skills and configuration files stay in place.

A nonempty `~/.codex/AGENTS.override.md` can take precedence over the shared
file. Keep the global file short to leave room for project instructions.

The global guidelines use caveman mode by default. Run `skillfile install`
from this checkout to install the version of Caveman in `Skillfile.lock`.
The `Skillfile` sets the user skill paths for Claude Code, Codex, and Cursor.
If the skill is absent, the global guidelines still give the steps for short
replies.

## Update

After you pull changes, start a new session to load updates through the links.
Run the same install command again if a language skill changes or if you add an
item or move the checkout. The installer uses `metadata.claude-paths` for the
Claude rule's top-level `paths` and copies the Markdown body. Edit the
repository skill to change a generated rule.

If you need extra Claude Code instructions, replace the
`~/.claude/CLAUDE.md` link with a regular file. Put
`@~/path/to/checkout/AGENTS.md` on its own line, then add your instructions.
If you run the installer again, it backs up that file and restores the link.

Keep credentials, local permissions, trusted project paths and command
approvals out of the repository. This includes `~/.codex/auth.json`,
`~/.claude/settings.local.json`, the full `~/.codex/config.toml` and
`~/.codex/rules/default.rules`.

## Verify

To test an installation without writing to your existing configuration, run
the installer with `HOME` set to a temporary directory. Run the headless
commands from a new empty directory with the same temporary home. If a
headless command requires authentication, use a sign-in for that test or
check the installed paths and file contents.

```sh
prompt='Quote the sentence in your loaded global instructions that tells you
to read the language guidelines. List the four language guidelines that you
can see. Load the Go guidelines, give the path or skill name, then show a
documented Go function that doubles an int. Put the function in your reply.
Keep the directory empty.'

codex exec --ephemeral --skip-git-repo-check -s read-only "$prompt"
claude -p "$prompt"
```

In Claude Code, the four language guidelines are rules. To check automatic
loading, ask Claude Code to read an existing Go file in a separate test folder
and check that it loads `go-guidelines.md` when it reads the file.
