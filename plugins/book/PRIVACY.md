# Book plugin: privacy policy

**Effective:** 18 December 2026 · **Applies to:** the `book` plugin for Claude Code, from
[github.com/SalmanslK/book-plugin](https://github.com/SalmanslK/book-plugin) · **Owner:** Salman Khan

## In short

The plugin collects nothing. It has no telemetry, no analytics, no server of its own, and it never
sends anything to its author. It works on files in your own repository. It reaches an outside service
only when you run a skill that is meant to, using your own account and credentials, and after you
approve the command.

## What the plugin reads

- Files in the repository you open in Claude Code: its docs, requirements, code, settings and git
  history.
- The project's own settings, through the project's command `python devtools/book.py` (part of the
  project, not of this plugin).

What it reads stays in your repository and your session, apart from what the table below says is sent to your team's
services. Claude Code itself sends what Claude reads to
Anthropic to answer you; that is covered by Anthropic's own terms and privacy policy, not this one.

## What the plugin writes

Files inside your repository (for example a defect row, a plan, an audit report), and only where the skill says
it will. `/book:check-sources` and `/book:sync-sources` save copies of the requirement documents and their comment
threads, with the commenters' names, under `requirements/`. Skills that change files show the change or ask first.

One file is written outside the repository: `/book:lead-tracker` keeps the project lead's private tracker (open
tasks, who owes what, people's names as they appear in the project) in a folder the lead names, on the lead's own
computer. It refuses a path inside a repository, so it is never committed, pushed or sent anywhere, and the lead can
delete it at any time. Each update keeps the one previous version beside it (`.previous.md`), and nothing older.

## Outside services, and when they are reached

The plugin holds no script. The scripts its skills run are the Book's, in your repository: those in
`devtools/skills/` make no network call, with one exception (`Publish-FeGuidesToDrive.ps1`, below), and run only
`git` and, for PDFs, `pdftotext` on your computer. The Book's command (`python devtools/book.py`) reaches a
service only through the commands in the table below (`book pr`, `book jira`, `book fsd-threads`, `book
requirements delta`, `book deploy`), each with your own credentials. These are your team's own services:
the plugin and its author run no server and receive nothing.

| Skill | Service | What is sent | Whose credentials |
|---|---|---|---|
| `/book:peer-review`, `/book:ship` | Your team's Bitbucket or GitHub | Your branch; a pull request and its description; review comments, and your replies to them. The pull request, its comments and your account id are read | Your own Bitbucket or GitHub token, read from your environment or credential store at the moment of use, and your git credentials for the push |
| `/book:lead-tracker` | Your team's Bitbucket or GitHub (read) | Nothing is sent; open pull requests and branches are read | Your own git credentials or token |
| `/book:publish-guides` | Your team's Google Drive folder | The project's front-end integration guides, as Google Docs | Your own `rclone` Google Drive remote |
| `/book:check-sources`, `/book:sync-sources` | Google Drive (read) | Nothing is sent; the client's requirement documents and their comments are read | Your own Google Drive connector in Claude, or the read-only Google credential you name in your private settings (`live_credential`: an `rclone` remote, or a command of yours that prints a token) |
| `/book:sync-threads` | The FSD Google Doc's comment threads | Replies, resolutions and new comments you approved one by one | Your own Google Drive connector in Claude |
| `/book:progress`, `/book:ship` | Your team's Jira (read) | Nothing is sent; issues are read, never created or changed | Your own Jira token |
| `/book:deploy` | Your team's own DEV or QA server, over SSH; after a deploy, its API | Commands that make the server pull the branch from your git remote and build it there, and the smoke tests' requests. The server's state and logs are read | Your own SSH key, and the smoke tests' accounts, read from your shell's environment; it refuses any other server |
| `/book:lead-tracker`, `/book:release-notes` | Your team's own DEV or QA server, over SSH (read) | Nothing is sent; it reads which build each server runs (`book deploy status`) | Your own SSH key |
| `/book:setup`, `/book:upgrade` | None: the plugin downloads nothing | Nothing. You fetch the Book release the skill names from github.com yourself, in your own terminal, by its exact commit; the skill checks the copy's commit and tree before anything in it runs | None |
| Skills that run `git fetch` | Your project's own git remote | Nothing beyond a normal `git fetch` | Your own git credentials |

`/book:setup` then runs that release's own `devtools/book.py init`, which installs the Book into the repository: its documents, checks and git hooks (`.githooks/`, switched on with `core.hooksPath`), and a Claude Code `PreToolUse` hook in `.claude/settings.json` that runs the Book's guard (`devtools/factory/hooks/guard.py`, through `run_guard.py`) on your computer before each file edit, shell command, read and MCP tool call. The guard sends nothing anywhere.

The same `.claude/settings.json` holds two more things, for everyone who opens the project:

- a Claude Code `SessionStart` hook (`devtools/factory/hooks/session_status.py`), which adds the project's own task
  progress and open tasks, from `docs/project.md`, to each session; `[book] session_status_chars = 0` turns it off;
- this plugin's marketplace (`SalmanslK/book-plugin` on GitHub, pinned to one release tag, with automatic updates off)
  and the plugin marked as enabled, so Claude Code offers each person the same version. Remove the two entries to stop that.

**The guard's log.** Each time the guard refuses or asks, it adds a line to `.factory/guard-log.jsonl` in your copy of
the repository: the time, the session's id, the rule, the tool, the path, the reason and a one-way hash (SHA-256) of the
command, never the command itself or a file's content. Git ignores the file, nothing sends it anywhere, and you can delete it at any time.

**Commit messages.** The Book leaves Claude Code's own attribution setting as you have it. A project may refuse the
attribution line with `[commits] attribution = "refuse"`.

Each of these runs only as part of the skill you are using. Commands that post, publish, push or deploy wait
for your yes in the session. The plugin never prints, stores or logs a credential.

## Retention

The plugin keeps no data. Files it writes live in your repository, or for the lead tracker in the lead's own folder,
under your control.

## Children

The plugin is a developer tool and is not intended for anyone under 18.

## Changes

A change to this policy is published in this file, with a new effective date, in the plugin's
repository.

## Contact

A security problem: report it privately, as [SECURITY.md](SECURITY.md) says. Anything else: open an issue at [github.com/SalmanslK/book-plugin/issues](https://github.com/SalmanslK/book-plugin/issues).
