---
title: Claude Code Getting Started
tags: [harness, reference, conflict]
summary: A beginner's path to installing Claude Code, running a first session safely and building basic habits, from Anthropic's docs and two independent guides that disagree on some requirements.
updated: 2027-01-02
sources:
  - data/raw/web/2027-01-02-code-claude-com-docs-en-quickstart-9b88f558.md
  - data/raw/web/2027-01-02-code-claude-com-docs-en-setup-d66cd5ea.md
  - data/raw/web/2027-01-02-www-builder-io-blog-how-to-use-claude-code-791d490b.md
  - data/raw/web/2027-01-02-www-whytryai-com-p-claude-code-beginner-guide-a58ed504.md
---

# Claude Code Getting Started

Claude Code is Anthropic's tool that reads a project's files, edits them and runs commands from plain-language requests. whytryai describes it as "Claude that can take action" and says it can help with practical tasks whether or not you work with code.

The install, requirement and command facts marked "docs" come from Anthropic's own documentation about its product (self-reported), captured 2027-01-02. Advice from Builder.io and whytryai is theirs. Builder.io sells a team product that its guide promotes. Versions, commands and prices change, so check the current docs before relying on them.

## Before you start

- **An account:** a Claude subscription (Pro, Max, Ultra, Team or Enterprise), a Claude Console account (pre-paid API credits) or access through a supported cloud provider (docs, self-reported). Both independent guides say there is no free use. Builder.io (captured 2027-01-02) puts Pro at $20 a month and calls it enough for learning and light daily use. whytryai recommends a subscription over pay-per-token credits. Nonprofit discounts are on [[Claude For Nonprofits Program]].
- **A terminal:** the docs have a separate terminal guide for people who have never used one. Claude Code is also offered on the web, as a desktop app, in VS Code and JetBrains IDEs and in CI (self-reported).

## System requirements (docs, self-reported)

| Item | Requirement |
|---|---|
| Operating system | macOS 13.0+; Windows 10 1809+ or Windows Server 2019+; Ubuntu 20.04+; Debian 10+; Alpine 3.19+ |
| Hardware | 4 GB+ RAM, x64 or ARM64 |
| Network and location | Internet connection; an Anthropic-supported country |
| Shell | Bash, Zsh, PowerShell or CMD |
| Git | Optional |

Builder.io gives narrower requirements (Ubuntu 22.04+, Debian 12+, Windows 11). See the conflict entry in `_conflicts.md`.

## Install

The docs recommend the native installer (self-reported).

| Platform | Command |
|---|---|
| macOS, Linux, WSL | `curl -fsSL https://claude.ai/install.sh \| bash` |
| Windows PowerShell | `irm https://claude.ai/install.ps1 \| iex` |
| Windows CMD | `curl -fsSL https://claude.ai/install.cmd -o install.cmd && install.cmd && del install.cmd` |
| Homebrew | `brew install --cask claude-code` |
| WinGet | `winget install Anthropic.ClaudeCode` |

The docs also list apt, dnf and apk repositories and an npm package, `npm install -g @anthropic-ai/claude-code@latest`. Builder.io says npm is no longer in the official docs, which the captured setup page contradicts (`_conflicts.md`).

Check the install with `claude --version`; `claude doctor` is also listed under verification (docs). Builder.io says that if `claude` is not found you should restart the terminal, and that PATH problems are the most common issue. It also says the native installer auto-updates while Homebrew and WinGet installs need manual updates. `claude update` updates by hand (docs). The default release channel is `latest`; `stable` is typically about a week older and skips releases with major regressions (self-reported).

### Windows

| Option | Needs | Sandboxing (docs) |
|---|---|---|
| Native Windows | Nothing extra; Git for Windows is optional | Not supported |
| WSL 2 | WSL 2 enabled | Supported |
| WSL 1 | WSL 1 enabled | Not supported |

Without Git for Windows, Claude Code runs shell commands through PowerShell; with it, it uses Git Bash (docs, self-reported). whytryai's author hit an error on a Windows laptop that was fixed by installing Git for Windows, and suggests pasting error screenshots to an AI for help. Builder.io advises using PowerShell as the terminal because "Git Bash has compatibility issues". whytryai also suggests running the terminal as administrator to avoid extra authorisation checks; neither the captured docs pages nor Builder.io gives that advice.

## First session

1. Go to a project folder and run `claude`. Sign in when asked (Builder.io: a one-time sign-in in the browser).
2. Ask questions before asking for changes, for example "what does this project do?" or "explain the folder structure" (docs).
3. Try one small change. Builder.io says Claude shows the proposed diff and asks for approval before modifying files.
4. Use plain requests for Git, such as "what files have I changed?" (docs).

### Keep it contained

- whytryai warns that Claude Code can modify and delete files in its working folder, so do not give it your whole drive; make a dedicated folder and start it there. The author says it will then see only that folder. The captured docs pages do not confirm that limit, and they list no sandboxing on native Windows.
- Builder.io says Claude asks before every file edit and shell command by default. `/permissions` can allow specific safe commands. It warns that `--dangerously-skip-permissions` removes all approval prompts.
- Builder.io strongly recommends Git as a safety net. Its checkpoints (`Esc Esc` or `/rewind`) cover only Claude's own file edits, not shell commands or outside changes.
- Builder.io says prompts and relevant file contents are sent to Anthropic's API. For organisation data, see [[Nonprofit Data Handling With AI]].

## Commands to know

| Command | What it does | From |
|---|---|---|
| `claude "task"` | Start with a first prompt | docs |
| `claude -p "query"` | Answer once and exit | docs |
| `claude -c` / `claude -r` | Continue the latest conversation in this folder / resume an earlier one | docs |
| `/help`, `/exit` | List commands; leave | docs |
| `/clear`, `/resume` | Start a new conversation; go back to an earlier one | docs |
| `/compact` | Shorten the history but keep key context | Builder.io |
| `/init` | Draft a CLAUDE.md for the project | Builder.io |
| `Shift+Tab` | Cycle permission modes (Builder.io: includes read-only Plan Mode) | docs |

## Habits

The docs advise being specific, giving step-by-step instructions and letting Claude explore before it builds.

Builder.io's advice:

- **Explore, Plan, Code, Commit:** read in Plan Mode, agree a plan, implement with approval, then review the diff and commit. Skip planning for small obvious fixes.
- **Give it a way to check its work:** tests, screenshots or expected outputs.
- **Manage context:** `/clear` between unrelated tasks, and start fresh after two failed corrections. See [[Context Compaction]].
- **Keep CLAUDE.md short:** it is the project instruction file Claude reads (`./CLAUDE.md` shared with the team, `~/.claude/CLAUDE.md` for yourself everywhere, `CLAUDE.local.md` for private overrides). Put in what Claude cannot work out from the files, and trim what `/init` drafts. [[AGENTS.md Context File Evaluation]] measured such files and found no significant gain in task success, at higher cost.

## See Also
- [[Claude For Nonprofits Program]] — related (discounted plans that include Claude Code)
- [[AGENTS.md Context File Evaluation]] — related (evidence on CLAUDE.md files)
- [[Context Compaction]] — related (what `/compact` does in general)
- [[Anthropic Academy Builder Learning Path]] — related (courses that follow installation)
