# Changelog

What each release of the book plugin changed, and which Book template release needs it. The Book pins a release in its `.claude/settings.json` (`ref`); its manifest's `plugin_min` is the oldest it accepts.

## 1.0.42

Installs Book v1.7.42: the commit check reads a hyphenated credit (`Made-with: Cursor`) as attribution, as it reads "Made with" (Book D224). `/book:upgrade` says what changes going to 1.7.42. No skill is added or removed.

## 1.0.41

Installs Book v1.7.41: the commit check lets through only an AI tool's own trailer, not any trailer that mentions a tool (Book D223). `/book:upgrade` says what changes going to 1.7.41. No skill is added or removed.

## 1.0.40

Installs Book v1.7.40, the v1.7 plan's last two tasks: a project's own checks run in the pull request's checks through `[hooks] ci_extra`, without declining the Book's files (Book D97), and `check-requirements.py` holds the requirements register against the source in the local CI, the packs' CI files and `book verify`. `/book:upgrade` says what to carry by hand going to 1.7.40. No skill is added or removed.

## 1.0.39

Each skill's description says only when to use it and what it is not for: the step summaries are gone, since a model can
follow a summary in place of the skill. The descriptions total 5,495 characters, from 8,920 of the 9,000 budget, and a
session's skill listing no longer cuts nine of them short. `/book:self-review`'s keeps "everything that differs from the
base branch", which its triggering case needs. The pin reader names a missing pin line, the skills check accepts the
newer frontmatter keys, and CI pins its actions by commit. Installs Book v1.7.39: `book verify` N22 says why a Book has
no files lock, and the tooling README matches the CLI (Book D220, D221, D222). No skill is added or removed.

## 1.0.38

`/book:progress` rechecks every open task against every merge there has been, not only the merges since its last run: one
an earlier run missed left its task open for good. It opens a merge's diff before marking a row, asks the person about
work done outside the repository, and says when its fetch failed. `/book:lead-tracker` calls a change to the repository
in progress only where an unmerged branch or an open pull request carries it. Installs Book v1.7.38, which changes
nothing but its plugin pin. No skill is added or removed.

## 1.0.37

`/book:lead-tracker` splits each owner's list into *Development* (the line ends in a change to the repository or in a
deployment, a server's settings included) and *Non-development* (everything else). Work that needs both is two lines, and
a line is named by its action or id, never its number. A tracker from before is sorted at its next update. Installs Book
v1.7.37, which changes nothing but its plugin pin. No skill is added or removed.

## 1.0.36

The skills carry no command that downloads: how a person fetches the pinned Book release is in the plugin's README, and
`/book:setup` and `/book:upgrade` point there and check the copy. `/book:commit` leaves AI attribution to the person's own
Claude Code setting and the project's `[commits] attribution`. `PRIVACY.md` adds the `SessionStart` hook, the marketplace
and plugin entries a Book's settings hold, and the guard's local log; `SECURITY.md` says how to report a security problem
privately. Installs Book v1.7.36. No skill is added or removed.

## 1.0.35

`PRIVACY.md` is checked against every skill and completed: `/book:ship` reads Jira and posts replies to review comments;
`/book:check-sources` can use the Google credential in the private settings, and saves the requirement documents and
their comments in the repository; `/book:deploy` uses the smoke tests' accounts, and has the server pull and build the
branch rather than sending it a build. `/book:publish-guides` runs its script under PowerShell's `RemoteSigned` policy,
not `Bypass`. Installs Book v1.7.35, which changes nothing but its plugin pin. No skill is added or removed.

## 1.0.34

For the Claude plugin directory's policy, the plugin has Claude download nothing. `/book:setup` and `/book:upgrade` give
the person the commands to fetch the pinned Book release in their own terminal, then check the copy's commit and tree
before anything in it runs; a copy the person already has works as before. The person deletes the copy, which is theirs.
`PRIVACY.md` lists GitHub beside Bitbucket, the read-only calls of `/book:lead-tracker` and `/book:release-notes`, and
the one file written outside the repository, the lead's private tracker. The skills that answer everyday requests
(commit, ship, self-review, peer-review, raise, plan, progress, impact) say they are for a repository with a Book, and
in one without a Book they say so and stop, mentioning `/book:setup` without offering it. `/book:lead-tracker` finds
its folder from the path given or asks, reading no other file for it.
Installs Book v1.7.34, which changes nothing but its plugin pin. `/book:upgrade` has the 1.7.34 hand step. No skill is
added or removed.

## 1.0.33

`/book:setup` installs Book v1.7.33: `book verify` no longer reads the `*None open*` row, which closing the last open
defect leaves, as a defect, so such a project reads READY again (D219). `/book:upgrade` has the 1.7.33 hand step. No
skill is added or removed.

## 1.0.32

`/book:setup` installs Book v1.7.32: the dotnet pack's generated API contracts list every declared status by its number,
where one such as `304` was listed as `0` (D217), and the Book's own self-tests pass on GitHub Actions again (D218).
`/book:upgrade` has the 1.7.32 hand steps. No skill is added or removed.

## 1.0.31

`/book:setup` installs Book v1.7.31, which carries 1.7.30 too: the FE guides publisher shows its own error when it stops
early, removes its worktree, and a `-WhatIf` run exits 0 (D216); `book upgrade` names its diff file from the resolved
path (D215).

New skill, `/book:lead-tracker`: the project lead's private list of everything still open, kept outside the repository, by
owner and in order. An update checks each line against the Book, git, the pull requests and the servers, removes a line
only with evidence, and keeps the previous version beside it; asking what is left, or what needs a browser check, writes
nothing. It works without a Book too. `/book:progress` points to it, and `/book:upgrade` has the 1.7.31 hand steps.

## 1.0.30

`/book:setup` installs Book v1.7.29: fixes from upgrading the first projects to 1.7.28 (see the Book's UPGRADE-NOTES): the
upgrade's diff file goes to the git directory in a worktree too, `book verify` can no longer wait on a git prompt, the AI
guide lists each skill once, `book review-scope` places tooling paths in a stack-free Book, and the tooling README says
`book pr` works on GitHub.

Skill text: `/book:upgrade` fetches the installed release's tag with the template before the report, so `--apply`
records the new version the first time, and has the 1.7.29 hand steps (the AI guide and tooling README to refresh by hand,
and the owners comment); `/book:self-review` says `book fingerprint` prints the hash alone and to write it as
`Fingerprint: <hash>`; `/book:self-review` starts no test run, build or `ci-local.sh` (it read the tests, never ran them), and stops any it started before the verdict, so nothing is left running to block the local CI.

## 1.0.29

`/book:setup` installs Book v1.7.28: the fixes from the first GitHub projects (see the Book's UPGRADE-NOTES): `book upgrade
--apply` merges the `.gitignore` block and creates `docs/release-notes/`; `book.yml` passes the pull request number the way
the commands take it and works on a manual run; `book ai-files` lets the pull request that adds the first owners pass;
`check-workflow.py` reads only `[checks] workflow_files`, so a project's own `ci.yml` is left alone; the github pack's
self-test no longer fails in a project; `ci-local.sh` runs every self-test folder.

Skill text, trimmed with nothing lost: `/book:sync-sources` (about 25% shorter; it points to `/book:check-sources` for
the diff, delta and thread mechanics instead of restating them), `/book:fact-check` (the old matrix is one note and a
column, not a parallel set of instructions), `/book:peer-review` (hard limits and posting steps tightened), and
`/book:publish-guides` (the Drive-title matching moves to `references/matching-docs.md`, read only when the dry run
lists unmatched Docs); `/book:upgrade` has the 1.7.28 hand steps.

## 1.0.28

`/book:setup` installs Book v1.7.27: `book init` takes `code_dirs`, so a project whose code is not under `src/` has its
branches tied to plans and `book impact` reading the right folders.

Skill text: `/book:setup` asks for `code_dirs`; `/book:check-consistency prose` is an opt-in wording pass (typos, doubled words,
terms spelled two ways) that never rewrites a rule; `/book:check-sources` moves its capture and delta mechanics into
`references/capturing-and-deltas.md`, read only when a source moved (the skill is about 18% shorter); `/book:upgrade` has
the 1.7.27 hand step.

## 1.0.27

`/book:setup` installs Book v1.7.26 (see the Book's UPGRADE-NOTES): an existing `.gitignore` gets the Book's rules, every
hook is made executable, a project's own pre-commit steps go in `[hooks] pre_commit_extra`, `[ai_files] solo` for a
project of one, a reviewed fixtures list for fake test data, neutral documents for a project with no FSD, no tracker
and stack `none`, a GitHub Actions workflow check, and archive links are checked (as warnings).

New skill: `/book:baseline` drafts a brownfield project's missing owner documents from its FSD, else its code, for
approval, and never overwrites a document that has content. Skill text: `/book:setup` says the `dotnet` stack is one
layout and that a Python project's `requirements/` is not `requirements.txt`, and points to `/book:baseline`.

## 1.0.26

`/book:setup` installs Book v1.7.25: `book pr`, `book ai-files` and `book protection` work on GitHub as on Bitbucket
(the host is read from `origin`; `github.py` returns Bitbucket's shapes, so each command is written once), a `github`
pack adds the Actions workflow, and a build's release notes belong to every Book, as `<env>-build-<n>.md`.

Skill text: `/book:peer-review` and `/book:ship` accept Bitbucket or GitHub (`references/github-api.md` is new);
`/book:release-notes` is a core skill that takes `qa`, `uat` or `prod` and leaves out the front-end section where the
fe-guides pack is not installed (it was an fe-guides pack skill); `/book:setup` offers the `github` pack;
`/book:upgrade` has the 1.7.25 hand steps; the README names GitHub as a supported host.

## 1.0.25

`/book:setup` installs Book v1.7.24: the guard refuses a search that would print the closed history
(`docs/archive`) into the session (D178); every session starts with `docs/project.md`'s generated status, through a
`SessionStart` hook (D179); `book plan-check` refuses a branch whose code changes are tied to no plan, in the local CI,
the pipeline and `book pr open` (D180).

Skill text: the review's Pass A (`/book:self-review`, `/book:peer-review`) makes feature code tied to no plan a
blocker and runs `book plan-check`; `/book:ship` names the plan refusal; `/book:upgrade` has the 1.7.24 hand steps
(`[plans] code_paths`, the plan-check step in a project's own CI copy, the `SessionStart` hook).

## 1.0.24

`/book:setup` installs Book v1.7.23: a promotion pull request runs `ci-local.sh --base origin/<destination>`,
which compares its task rows, tier and branch checks with the branch it merges into (D176); `book deploy check`
says a settings check that timed out or did not reach the box checked nothing, not that settings are missing
(D177).

Skill text: `/book:ship` passes `--base origin/<destination>` to the local CI on a promotion pull request;
`/book:deploy` says a settings check that timed out or missed the box is the slow-box or connection case, not a
missing setting.

## 1.0.23

`/book:setup` installs Book v1.7.22: `close_defect.py` finds a defect in any table under `## Open` (D173); a
change only to a smoke test runs the build tier, not the full local CI (D174); the guard's refusal of a change
to `requirements/` says a wrong file is the person's to move (D175).

Skill text: `/book:raise` says the close script reads every Open table; `/book:check-sources` says a file put
in `requirements/` by mistake, or a snapshot to replace, is the person's to move, and never to work around the
guard.

## 1.0.22

`/book:setup` installs Book v1.7.21: `book deploy check` no longer stops on a box with a slow disk.
`docker system df` has its own time limit and only warns when it runs out, an SSH call's limit is the
`[deploy] ssh_seconds` setting, and a cut-off probe names the step it stopped in (D172).

Skill fix: `/book:deploy` lists the new warning and the cut-off probe among the check's outcomes, and says
the person raises `ssh_seconds` through a pull request; the agent never retries with a longer limit.

## 1.0.21

`/book:setup` installs Book v1.7.20: the release-script tests no longer fail in projects, the upgrade report shows
the template's change to a declined file, `upgrade --apply` rewrites a stale rules table, verify skips a skill
folder holding only Python's cache, and check-rules refuses `book impact` as an enforcer (D166-D171).

Skill fix: `/book:upgrade` checks whether a `chore/book-upgrade-<version>` branch of that name is already merged
before using it, and cuts a fresh one if so; it says `--apply` now refreshes the rules table.

## 1.0.20

`/book:setup` installs Book v1.7.19: the guard sees more ways onto a protected branch, more credential
printers and commands run through wrappers; upgrade, check-rules, `pr open`, local CI and the private-data scan
are tighter; docs drift fixed (D152-D165).

Skill fixes: `/book:commit` stops on a detached HEAD, and says a recipe's phase commit skips recording the
verdict as well as the review. `/book:ship` writes the PR body in a `tempfile.mkdtemp()` folder, which `pr open`
accepts on every system. `/book:setup` leaves the owners for after init (`book pr whoami` needs the Book) and
names a refused commit or tree. `/book:upgrade`'s description says it hands review and the PR to
`/book:self-review` and `/book:ship`, and it deletes the fetched copy as setup does (`Remove-Item -Recurse
-Force` on Windows). `/book:publish-guides` reads the packs through `book config` and says its script needs
Windows PowerShell; the README lists PowerShell. `/book:deploy` allows only `config deploy.runbook` before a
refusal; `/book:peer-review` fetches before it reads `origin/<source>`.

CI fetches the Book commit the setup skill pins (and its tag) and checks its tree, the tag's commit and every
flag a skill passes, against that subcommand's own flags in the release's parser. Tests also check each README
names the pinned tag and commit and the CHANGELOG's top heading is the plugin version. Evals: b2 really sits on
`main`; b1 fails on any id but D901; triggering cases grade the Skill call itself; the scaffolds pick a python
that runs; `run.sh` checks its argument before it deletes anything.

## 1.0.19

`/book:setup` installs Book v1.7.18 (the guard refuses a git command built at run time and more credential
read-outs; a template-only pin test no longer runs in projects: D146-D151). The README says what the skills need
beyond git and Python (`python` by that name, and `sh`, `pdftotext`, `rclone` or `ssh` for a few skills). Tests
now check every flag and `pr` action a skill passes to the Book, and the eval suite (each case's name, skills,
scaffold and executable bit). The evals clone the Book release setup installs (`BOOK_REF`), run on macOS
(`sed -i.bak`, `python3`), and `run.sh all` runs both sets and keeps each one's results.

## 1.0.18

`/book:setup` installs Book v1.7.17, so a new Book starts with the D144 and D145 fixes (1.0.17 installed 1.7.14,
whose self-tests fail in a project and on Linux and macOS), and with the tighter deploy rule: asked in plain words
to deploy, Claude answers first "type `/book:deploy`". The `claude plugin eval` suite is now in `evals/` (not
shipped).

## 1.0.17

`/book:raise` closes a defect with the Book's `close_defect.py` (a Book from 1.7.14), which never reads the whole
archive. CI runs the plugin's tests on Linux, macOS and Windows. Installs Book v1.7.14.

## 1.0.16

Skills that act only when asked: `/book:progress` answers "what is left?" read-only and stops on any uncommitted
change; `/book:self-review` in the session that wrote the change hands off to a subagent; `/book:deploy` refuses a
target past DEV and QA before any command; `/book:check-sources` records `could not check — threads` where it
cannot read them. Clearer steps in `/book:commit` (how to read `[commands]`), `/book:plan` (the branch and the
roles), `/book:raise`, `/book:upgrade` (what apply leaves unstaged; a template with no tags) and `/book:setup`
(`jira_site = "none"`). Installs Book v1.7.13.

## 1.0.15

Installs Book v1.7.12, which gives a new Book `devtools/factory/deltas.py`: with 1.7.8 to 1.7.11 every `book`
command in a newly set-up Book failed (Book D125). No skill changes.

## 1.0.14

`/book:deploy` starts only when the person types it (`disable-model-invocation`); `/book:flow` asks for it at its step. Shorter skill descriptions. Installs Book v1.7.11, which pins this release and raises `plugin_min` to 1.0.9.

## Before 1.0.14

Book template v1.6.0 to v1.6.3 need this plugin at 0.7.0 or later (its `plugin_min`; v1.5.1 needs 0.6.1, v1.5.0
0.6.0). From 0.6.0 a skill runs only `python devtools/book.py`, the Book's command since template v1.4.0. From
0.7.0 the scripts read a Book's settings through its own loader (`devtools/factory/book_config.py`:
`factory.toml` over the Book's defaults, from template 1.6) and an older Book's `factory.toml` as before;
`/book:raise` writes a defect's Type and Source and a question's State where the ledgers have them, and
`/book:check-sources` proposes each question's State. From 0.8.0 the skills take the base branch from a Book's
`base_ref` and the protected branches from its settings, not a fixed `dev`; `/book:raise close` closes a fixed
defect before its review; `/book:fact-check before-build` writes the tests a module owes into the matrix before
its code; and `/book:progress` suggests tickets, never creating one. In a 1.6 Book `/book:fact-check` writes the requirements register (`docs/requirements/`), `/book:sync-sources` marks a changed requirement `REVERIFY`, and `/book:ship` and `/book:peer-review` check the Git host first, as `book pr` works with Bitbucket only. 0.8.1 changes no skill: the plugin's README says what it runs and sends, with example prompts, troubleshooting and support, and `PRIVACY.md` is its privacy policy, for Anthropic's plugin directory. From 0.9.0 the plugin works on any codebase: in a repository without a Book, every other skill offers `/book:setup` instead of failing. From 1.0.0 the plugin holds no script (the skills run the Book's, in `devtools/skills/`), and from 1.0.4 it pre-approves no command, as Book 1.7.4's shared settings approve none.
