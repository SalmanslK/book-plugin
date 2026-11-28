# Book plugin

The Book plugin gives Claude Code the skills and agents for a project made from the Book boilerplate.
The Book is a set of documents that say what a project builds, why, how, and what is done, kept true
by checks in the project's own repository. This plugin carries the skills that work on those documents:
plan a feature, raise a defect or a question, review a branch or a pull request, commit and ship,
check the client's requirements, keep the docs consistent, track progress, and set up or upgrade a
Book. Skills are called with the plugin's name in front, such as `/book:self-review` or `/book:plan`.

It works on any codebase, in any language. The Book itself (its docs, settings, checks and guard) lives
in the project's own repository; `/book:setup` installs it there, and every other skill then reads it
from the project's root and runs the project's command, `python devtools/book.py`.

## Install

```
claude plugin marketplace add SalmanslK/book-plugin
claude plugin install book@book-plugins
```

A Book names the plugin in its shared `.claude/settings.json`, pinned to a release tag, so everyone who
opens the project is offered the same version.

## Use it on your own codebase

It needs git and Python 3.11 or later; nothing else, whatever language the code is in.

1. Install the plugin (above) and open your repository in Claude Code.
2. Run `/book:setup`. It asks a few questions (the product's name, its branches, its tracker), downloads the
   Book release it is pinned to (once, after your yes, into a temporary folder it removes afterwards),
   installs the Book into your repository on a `chore/book-setup-<name>` branch, and checks it. An existing
   repository keeps every file it has: setup only adds what is missing.
3. Fill what `book verify` lists as `TO FILL` (the specification, the owners), then start with `/book:plan`
   or `/book:flow`.

## Try it

[book-demo](https://github.com/SalmanslK/book-demo) is a small, made-up lending-library API with its
Book filled in: requirements, a plan, open defects and questions, code and tests. Clone it, open it in
Claude Code with this plugin installed, and try the prompts below. It needs Python 3.11+ and git, and no
account anywhere.

## Example prompts

- "What should I run? A new version of the FSD just came in." (`/book:flow` names the steps.)
- "Raise a defect: returning a book that was never borrowed answers 500." (`/book:raise` writes the row
  with the next free id.)
- "Does the code match the FSD for the Loans module?" (`/book:fact-check loans` reports each requirement
  as built, missing or contradicted.)
- "Review my branch before I open the pull request." (`/book:self-review` gives READY or NOT READY.)
- "What is left?" (`/book:progress` brings the plans' tasks up to date with what merged.)

## What it runs and what it sends

Every skill reports or asks before it changes a file, and waits for a yes before anything leaves your
computer. The plugin has no telemetry and no server of its own: see [PRIVACY.md](PRIVACY.md).

- **Commands it may run without asking** (each skill lists them in its `allowed-tools`): read-only `git`
  commands, `git fetch`, the project's own `python devtools/book.py` reports and checks, and edits to the
  documents the skill owns (for example `docs/Audit/**` for `/book:fact-check`).
- **Its scripts** are plain Python, plus one PowerShell script, all readable in `skills/*/scripts/`:

| Script | What it does | Network |
|---|---|---|
| `raise/scripts/next_id.py` | The next free defect and question id across every branch | none (local `git`) |
| `check-guides/scripts/guides_check.py` | Compares each front-end guide with the API contracts and the code | none (local `git`) |
| `check-permissions/scripts/permission_map.py` | Lists the permissions the code declares and uses | none |
| `sync-sources/scripts/fsd_diff.py` | Compares two FSD versions section by section | none (`pdftotext`, `git diff`) |
| `sync-sources/scripts/fsd_comments.py` | Shortens the FSD comments the Drive connector returned | none |
| `sync-sources/scripts/heading_guard.py` | Checks a trim kept every heading and claim | none (local `git`) |
| `sync-sources/scripts/id_status.py` | Lists defect and question ids and their status | none (local `git`) |
| `publish-guides/Publish-FeGuidesToDrive.ps1` | Uploads the guides to the team's Drive folder | Google Drive, through your own `rclone` |

- **Outside services**, each only on the skill that needs it and with your own credentials: Bitbucket
  (`/book:peer-review`, `/book:ship`), Google Drive (`/book:publish-guides`, `/book:check-sources`), Jira,
  read only (`/book:progress`), and your own DEV or QA server (`/book:deploy`). Those skills pre-approve
  no command: you approve each one.

## Troubleshooting

- **"No Book here"** or **"devtools/book.py not found"**: the repository has no Book yet. Run
  `/book:setup`; it installs one. To try the plugin first, open
  [book-demo](https://github.com/SalmanslK/book-demo).
- **`/book:setup` cannot download the Book**: it needs git, Python 3.11+ and access to github.com. Behind a
  proxy, clone `https://github.com/SalmanslK/book-boilerplate` at the tag `/book:setup` names yourself, and
  tell it where the copy is.
- **A skill is missing or has an old name**: run `claude plugin marketplace update book-plugins`, then
  restart Claude Code. A Book pins a version in `.claude/settings.json`; `/book:upgrade` moves it.
- **`book verify` says NOT READY**: it names each gap and the file to fill; `/book:setup` walks them.
- **A command keeps asking for approval**: that skill does not pre-approve it, by design. Approve it in
  the session, or add it to your own permission rules.
- **`/book:peer-review` or `/book:ship` cannot reach the Git host**: `book pr` works with Bitbucket
  only; on another host, open the pull request by hand.

## Support

Report a problem or ask a question in [GitHub Issues](https://github.com/SalmanslK/book-plugin/issues).

## Headless runs

A headless session (`claude -p`) in the default permission mode refuses a shell command that chains or
pipes (`&&`, `;`, `|`, `$(…)`, a `for` loop) unless the permission rules allow every command in it,
because nobody is there to approve it. The skills prefer the Grep and Glob tools and one command per
call. Where a recipe still pipes (the `pdftotext` recipes in `fact-check/references/reading-the-fsd.md`,
the PDF fingerprint in `check-sources/references/diffing-and-capturing.md`), run that step
interactively, or start the run with each command allowed, for example
`claude -p --allowedTools "Bash(pdftotext *)" "Bash(awk *)" "Bash(wc *)" "Bash(git *)" …`.

## Licence

All rights reserved, with use permitted as the [LICENSE](LICENSE) file in this folder sets out.
