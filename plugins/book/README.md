# Book plugin

The Book plugin gives Claude Code the skills and the reviewer agent for a project made from the Book boilerplate.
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

It needs git and Python 3.11 or later, whatever language the code is in. The skills run `python`: where only
`python3` exists (stock Linux and macOS), make `python` name it (`python-is-python3`, or an alias). A few skills
need one more tool, only when used: `sh` for the local CI (`/book:ship`; Git Bash on Windows), `pdftotext`
to read an FSD that is a PDF, `rclone` and Windows PowerShell (`powershell`) to publish the guides to Drive (the
publish script is Windows-only: `pwsh` on macOS or Linux cannot run it), and `ssh` to deploy.

1. Install the plugin (above) and open your repository in Claude Code.
2. Get the Book release this plugin installs ([below](#get-the-book-release)), then run `/book:setup`. It asks a few
   questions (the product's name, its branches, its tracker), checks the copy's commit and tree, installs the Book into
   your repository on a `chore/book-setup-<name>` branch, and checks it. An existing repository keeps every file it
   has: setup only adds what is missing.
3. Fill what `book verify` lists as `TO FILL` (the specification, the owners), then start with `/book:plan`
   or `/book:flow`.

## Get the Book release

The plugin has Claude download nothing: you fetch the Book yourself, once, in your own terminal. This plugin installs
Book v1.7.40, commit `91244f43c61b…`. With `<folder>` an empty folder outside your repository:

```sh
git init --quiet "<folder>/book"
git -C "<folder>/book" fetch --quiet --depth 1 https://github.com/SalmanslK/book-boilerplate 91244f43c61beba681d0f3bb378266b654e59bd4
git -C "<folder>/book" checkout --quiet --detach FETCH_HEAD
```

The fetch names the commit, not a tag, so nothing else can arrive. Then give `/book:setup` the folder `<folder>/book`;
it stops unless the copy's commit and tree are the ones it expects.

**To upgrade a Book** (`/book:upgrade`), also fetch the release your project has now (`book_version` in
`devtools/factory/factory.toml`), which the tool compares with and never runs:

```sh
git -C "<folder>/book" fetch --quiet --depth 1 https://github.com/SalmanslK/book-boilerplate tag v<book_version>
```

You can delete `<folder>` afterwards.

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
- "Update my tracker." (`/book:lead-tracker` keeps the lead's private list of everything still open, outside the repository.)
- "What is left?" (`/book:progress` brings the plans' tasks up to date with what merged.)

## What it runs and what it sends

Every skill reports or asks before it changes a file, and waits for a yes before anything leaves your
computer. The plugin has no telemetry and no server of its own: see [PRIVACY.md](PRIVACY.md).

- **The plugin holds no script and pre-approves nothing but reading files** (`Read`, `Grep`, `Glob`). It is
  instructions only.
- **The commands its skills run** are the Book's, in your own repository, readable there: `devtools/book.py`,
  the checks in `devtools/checks/`, and the skills' scripts in `devtools/skills/` (the next free defect id,
  the guide and permission checks, the FSD comparisons, and the one PowerShell script that uploads the
  front-end guides to Drive through your own `rclone`). Nothing pre-approves them: each asks you first,
  and you may allow the ones you trust for yourself.

- **What `/book:setup` installs**, in a repository with no Book and after your yes: you fetch the Book release it names from github.com in your own terminal (by its exact commit id; setup stops if the commit or its tree differs), and setup runs that copy's `book init`, which writes the Book's documents and checks, switches on its git hooks (`.githooks/`), and writes `.claude/settings.json` with a `PreToolUse` hook that runs the Book's guard before each file edit, shell command, read and MCP tool call (its refusals are noted in a local, git-ignored `.factory/guard-log.jsonl`), a `SessionStart` hook that shows each session the project's open tasks, and this plugin's marketplace and plugin entries. All of it is in your repository, readable, and changes only through a pull request.

- **Outside services**, each only on the skill that needs it and with your own credentials. The Git host is
  **Bitbucket or GitHub** (`book pr`: show, comment, open, describe, resolve; `book ai-files`; `book protection`,
  which on GitHub reads classic branch protection, not rulesets). On any other host those commands stop and say
  so, and the rest of the Book works. The Git host
  (`/book:peer-review`, `/book:ship`), Google Drive (`/book:publish-guides`, `/book:check-sources`, and `/book:sync-threads`, which posts to the FSD's
  comment threads only what you approve), Jira,
  read only (`/book:progress`), and your own DEV or QA server (`/book:deploy`). Those skills pre-approve
  no command: you approve each one.

## Troubleshooting

- **"No Book here"** or **"devtools/book.py not found"**: the repository has no Book yet. Run
  `/book:setup`; it installs one. To try the plugin first, open
  [book-demo](https://github.com/SalmanslK/book-demo).
- **Fetching the Book fails**: it needs git, Python 3.11+ and access to github.com. Behind a proxy, fetch
  `https://github.com/SalmanslK/book-boilerplate` at the commit `/book:setup` names (`git fetch --depth 1 <url> <commit>`)
  any way that works for you, and tell setup where the copy is; it checks the commit and tree.
- **A skill is missing or has an old name**: run `claude plugin marketplace update book-plugins`, then
  restart Claude Code. A Book pins a version in `.claude/settings.json`; `/book:upgrade` moves it.
- **`book verify` says NOT READY**: it names each gap and the file to fill; `/book:setup` walks them.
- **A command keeps asking for approval**: every command asks, by design (from Book 1.7.4 the shared
  `.claude/settings.json` approves none). Allow the ones you trust for yourself, in your own
  `.claude/settings.local.json` or `~/.claude/settings.json`, never in the shared file.
- **"An older Book"** or **`devtools/skills/` not found**: the Book is older than 1.7.0, which brought the
  skills' scripts into the repository. Run `/book:upgrade`.
- **`/book:peer-review` or `/book:ship` cannot reach the Git host**: `book pr` works with Bitbucket and
  GitHub only; on another host, open the pull request by hand.

## Support

Report a security problem privately: see [SECURITY.md](SECURITY.md).

Report a problem or ask a question in [GitHub Issues](https://github.com/SalmanslK/book-plugin/issues).

## Headless runs

A headless session (`claude -p`) in the default permission mode refuses a shell command that chains or
pipes (`&&`, `;`, `|`, `$(…)`, a `for` loop) unless the permission rules allow every command in it,
because nobody is there to approve it. The skills prefer the Grep and Glob tools and one command per
call. Where a recipe still pipes (the `pdftotext` recipes in `fact-check/references/reading-the-fsd.md`,
the PDF fingerprint in `check-sources/references/diffing-and-capturing.md`), run that step
interactively. Allowing a whole command family for a headless run (`Bash(git *)`, `Bash(awk *)`) would
let it push, delete a branch or run any program unasked; allow, if anything, only the exact read-only
forms that step runs.

## Licence

All rights reserved, with use permitted as the [LICENSE](LICENSE) file in this folder sets out.
