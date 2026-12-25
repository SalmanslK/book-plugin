---
name: upgrade
description: >
  Use when a project's Book should move to a newer template release — "upgrade the Book", "take the new
  release". Not for a new Book or verifying one (book:setup).
allowed-tools: Read, Grep, Glob
---

# /book:upgrade — the project's Book, at the newer release

**A script compares; this skill decides with the person.** `book upgrade` (in the newer
template's checkout) says, for every file the template owns, whether the project can take the new
copy. This skill runs it, shows the person what it means, applies only what they approve, and carries
over by hand what the tool never writes. One project, one branch, one pull request.

*The Book's command is `book`: `python devtools/book.py <command>` from the project's root.*
*No Book here?* A repository without `devtools/book.py` has no Book: say this skill works only in a repository with a Book (`/book:setup` installs one, if the person wants it), and do nothing else.

## Must never

- apply before the person has seen the report;
- overwrite a file the project changed (`CHANGED`, `CONFLICT`): the project's lines win, and the
  template's change is carried over by hand where it still applies;
- write a project's settings from another project's values, or copy a project's name, path or key
  into the template's files;
- edit `requirements/`, or a generated doc by hand;
- commit to a protected branch, skip hooks, or delete a branch;
- report a check that could not run as passed.

## What the tool never writes

`book upgrade --apply` writes the `BEHIND` and `NEW` template files, and stamps
`book_version` in `devtools/factory/factory.toml` once nothing is left to merge (step 3). From 1.7.20 it
also rewrites a stale rules table in `devtools/README.md` (`check-rules.py --write`) and stages it; before
1.7.20, run that yourself before the first commit, or the pre-commit hook refuses it. Going to 1.6 it
also rewrites the project's own files once: every `CLAUDE.md` (the `SPLIT` lines), `factory.toml`, and
`devtools/factory/book-files.lock` ([legacy migrations](references/legacy-migrations.md)). **Everything else is this skill's to
carry, by hand, with the person:**

- **The project's settings.** From 1.6 the Book's defaults files (`devtools/factory/book-defaults*`)
  supply every new key and code rule, so `factory.toml` holds only the project's own values and
  exceptions; read the report's `CONFIRM factory.toml` lines for what the defaults add. Before 1.6, a
  new release's new sections (an allow-list, a check's settings, a pack's `factory-append.toml`) are
  never added, and a new check fails on its first run without them: read the release's notes and the
  template's `devtools/factory/book-template/skeletons/factory.toml.tmpl` for what is new. Every
  allow-list entry gets its reason.
- **The project's documents.** `docs/` (but the plan template) is the project's. A rule the release
  adds to `docs/CLAUDE.md` or another owner document shows up as a `CONFLICT` or not at all: add it by
  hand.
- **Files the project keeps on purpose** (its own CI script, generator wording, a stricter check):
  they stay `CHANGED`. A pack file the project replaces with its own goes into `[book] declined`, so
  the report stops offering it.

## Steps

### 1. Before the report

- **The template.** Ask where the newer template's checkout is, and which release (`git tag --list`,
  run in that checkout). It must hold the tag of the installed release, `v<book_version>`, too: the
  tool rebuilds the installed copy from it. **No checkout:** this session downloads nothing. Point the person to the plugin's
  [README](../../README.md#get-the-book-release), which says how to get **only the release this plugin pins** (setup
  step 0) and the installed release's tag, and wait until they name `<folder>/book`.
  The tool reads the installed release's tag as data to rebuild the old copy and never
  runs it; without it, the first `--apply` leaves `book_version` where it was and has to be run twice. Then check the copy
  (it reads only the local folder): `git -C "<folder>/book" rev-parse HEAD "HEAD^{tree}"` must print the commit and
  the tree that step names; if either differs, stop and say so. A different target release, or no network: the
  person names a checkout they have checked themselves. At the end, say the person can delete `<folder>`
  (`rm -rf "<folder>"`, or in PowerShell `Remove-Item -Recurse -Force "<folder>"`); it is theirs, so this skill does not.
  `<template>` below is that checkout.
- **Check the project can be compared:** `devtools/factory/factory.toml` has `[book] name`, `slug`
  and `env_prefix`, and a semver `book_version` (`1.2.8`). A Book installed before init wrote them
  needs them added first, set to the release it matches; a date-style version reads as newer than
  every release. It also needs `[book] stack` and `[book] packs` (what was installed): without them the
  upgrade compares no pack files and verify skips the pack checks.
- **Branch:** `chore/book-upgrade-<version>`, cut from the base with `--no-track`, holding nothing
  else. Check it before the first edit. **A branch of that name already exists?** Fetch the base and
  check whether it is merged (`git merge-base --is-ancestor <branch> origin/<base>`; a squash merge
  shows instead as its pull request merged). Merged: never reuse it, since commits on it open no new
  pull request; cut a fresh `chore/book-upgrade-<version>-2` from the base. Not merged: it is the
  upgrade in progress; carry on there.

### 2. The report (read-only)

From the project's root, with the **template's** copy of the command (the project's own is the old
release):

```sh
python <template>/devtools/book.py upgrade --target .
```

Each file the template owns gets one state:

| State | Means | Then |
|---|---|---|
| `CURRENT` | already the new copy | nothing |
| `BEHIND` | the project never changed it; the template did | `--apply` updates it |
| `NEW` | the template adds it | `--apply` creates it |
| `CHANGED` | the project's own edit; the template did not change it | kept |
| `CONFLICT` | both changed it | kept; the report shows the template's change to carry by hand |
| `REMOVED` | the project deleted it | left absent; confirm on purpose, or a renamed path (below) |
| `DROPPED` | the new template no longer has it | kept; the person reads why, then deletes it or keeps it |
| `RETIRED` | a file of the Book's own template copy (`devtools/factory/book-template/`), unchanged, that the new template dropped | `--apply` removes it, staged |
| `SPLIT` | a `CLAUDE.md` the Book owned before 1.6, the project's own from now on | kept, importing the Book's rules: never delete it |
| `UNKNOWN` | no installed version to compare | kept; read its diff |
| `DECLINED` | in `[book] declined` | never written |
| `RESOLVED` | a conflict or removal a person already settled | kept |

Show the person the counts, every file under *For a person* (`CONFLICT`, `REMOVED`, `DROPPED`, `UNKNOWN`;
each is listed there once), and the report's *Diffs to decide on*. The diffs of the `BEHIND` and `NEW`
files, which `--apply` takes without a decision, are in the file the report names (`--diffs <path>`
chooses it): offer it, never paste it whole. **Then stop for their approval.**

**Read `REMOVED` twice.** A pack file whose path the template renames with the project's name, while
the project kept the old path, shows as `REMOVED` though it is there. Find it by content before
calling it deleted.

### Book files the project changed

From 1.6, on every upgrade:

- **`[book] drift_accepted`.** A Book file the project changed is kept and listed there, so check-book
  warns rather than fails. Settle each entry in this pull request or the next: move the change to a
  setting (a project key wins; `[extend.<table>]` adds to a list) or to the project's `CLAUDE.md`, or
  list the file under `[book] declined` if the project owns it now (never a defaults file or a
  `.claude/book/` file: check-book fails such an entry); then take the entry out.
- **Going to 1.7.4** (from a Book at 1.7.0–1.7.3). The shared `.claude/settings.json` approves no command (boilerplate defect D114, fixed in v1.7.4). Where the
  project's copy is `CHANGED` or a `CONFLICT`, delete its `permissions` block; a person keeps their own
  approvals in `.claude/settings.local.json`. A file settled by hand as other than the Book's copy is
  named by `--apply` (`CONFIRM ... settled by hand`): list it under `[book] declined` or `drift_accepted`.
- **Going to 1.7.42.** Nothing to carry by hand: the upgrade takes the commit check, which now reads a hyphenated credit (`Made-with: Cursor`) as attribution. With `attribution = "refuse"`, a commit message carrying such a trailer is refused: drop the trailer. A `CHANGED` `.claude/settings.json` moves `ref` to `v1.0.42` by hand.
- **Going to 1.7.41.** Nothing to carry by hand: the upgrade takes the commit check, which now lets through only an AI tool's own trailer. A commit message that relied on another trailer naming a tool is refused: drop the trailer. A `CHANGED` `.claude/settings.json` moves `ref` to `v1.0.41` by hand.
- **Going to 1.7.40.** A project that declined a pack's CI file adds its two new steps by hand (`python devtools/checks/check-requirements.py`, `sh devtools/checks/project-steps.sh ci_extra`); one that declined the pre-commit hook or `ci-local.sh` to run a check of its own moves that check to `[hooks] pre_commit_extra` or `ci_extra` and takes the Book's file back. With a register, run `check-requirements.py` once: a renamed test or an id no row has now fails the local CI. A `CHANGED` `.claude/settings.json` moves `ref` to `v1.0.40` by hand.
- **Going to 1.7.39.** Nothing to carry by hand: the upgrade takes `book verify`'s N22 message and the tooling README into the files the project never changed. A `CHANGED` `.claude/settings.json` moves `ref` to `v1.0.39` by hand.
- **Going to 1.7.38.** Nothing to carry by hand: the template is unchanged. A `CHANGED` `.claude/settings.json` moves `ref` to `v1.0.38` by hand.
- **Going to 1.7.37.** Nothing to carry by hand: the template is unchanged. A `CHANGED` `.claude/settings.json` moves `ref` to `v1.0.37` by hand.
- **Going to 1.7.36.** The Book no longer blanks Claude Code's `attribution`: each person's own setting decides whether a commit names the AI tool. A project that wants none adds `[commits]` with `attribution = "refuse"` to `factory.toml`: ask the person which. A `CHANGED` `.claude/settings.json` loses its `attribution` block (or keeps it on purpose) and moves `ref` to `v1.0.36` by hand.
- **Going to 1.7.35.** Nothing to carry by hand: the template is unchanged. A `CHANGED` `.claude/settings.json` moves `ref` to `v1.0.35` by hand.
- **Going to 1.7.34.** Nothing to carry by hand: the template is unchanged. A `CHANGED` `.claude/settings.json` moves `ref` to `v1.0.34` by hand.
- **Going to 1.7.33.** Nothing to carry by hand: `book verify` now passes the `*None open*` row closing the last defect leaves. A `CHANGED` `.claude/settings.json` moves `ref` to `v1.0.33` by hand.
- **Going to 1.7.32.** A project with the dotnet pack runs `python devtools/checks/gen-api-contracts.py` and commits the result in the same pull request: a status such as `304` was listed as `0`, and the contracts check fails until it is regenerated. A `CHANGED` `.claude/settings.json` moves `ref` to `v1.0.32` by hand.
- **Going to 1.7.31.** Add the `/book:lead-tracker` row to the project's `AI-DEVELOPMENT-GUIDE.md`, under `/book:write-for`, from its skeleton. A worktree an earlier failed guides publish left behind (`fe-guides-*` in `git worktree list`) is named to the person, who removes it. A `CHANGED` `.claude/settings.json` moves `ref` to `v1.0.31` by hand.
- **Going to 1.7.29.** The upgrade never rewrites two files the project owns, so compare `AI-DEVELOPMENT-GUIDE.md` and `devtools/README.md` with their skeletons and take what 1.7.25 to 1.7.29 changed (the *Which docs skill* table with a row per skill, `book pr` on GitHub as on Bitbucket, *Turning CI on*, *The pull request description*); a guide that lists `/book:release-notes` twice drops the old `(fe-guides pack)` row. Add the owners comment above `[ai_files] owners` in `factory.toml` (the Book's UPGRADE-NOTES 1.7.29 has its text). A `CHANGED` `.claude/settings.json` moves `ref` to `v1.0.30` by hand.
- **Going to 1.7.28.** `check-workflow.py` reads only `[checks] workflow_files` (default `.github/workflows/book.yml`): a project's own `ci.yml` beside it is not read unless listed there, and one that edited the script to read only `book.yml` takes the Book's again. A project on a 1.7.25 to 1.7.27 `book.yml` takes the new one, or changes `ai-files --number "<n>"` to `ai-files "<n>"`, the same for `pr-check`, and gives a manual run a base (`BASE: ${{ github.base_ref || github.event.repository.default_branch }}`). The project's own `AI-DEVELOPMENT-GUIDE.md` gets the six docs-skill rows it lacked, if it kept its copy. `--apply` now merges the Book's `.gitignore` block and creates `docs/release-notes/`. A `CHANGED` `.claude/settings.json` moves `ref` to `v1.0.29` by hand.
- **Going to 1.7.27.** A project whose code is not under `src/` sets `[plans] code_paths` and `[impact] source_roots` to its folders (`book init` now writes them from `code_dirs`). A `CHANGED` `.claude/settings.json` moves `ref` to `v1.0.28` by hand.
- **Going to 1.7.26.** A project with its own `.githooks/pre-commit` moves its steps into scripts, lists them under `[hooks]
  pre_commit_extra` in `factory.toml`, and takes the Book's hook. A project of one person sets `[ai_files] solo = true`. One
  that keeps fake tokens in tests lists them in `devtools/checks/private-data-fixtures.txt` (new). A `CHANGED`
  `.claude/settings.json` moves `ref` to `v1.0.27` by hand.
- **Going to 1.7.25.** `book pr`, `ai-files` and `protection` work on GitHub as on Bitbucket (the host is read from
  `origin`), and a build's release notes belong to every Book. A project on GitHub adds `"github"` to `[book] packs`
  so `--apply` writes `.github/workflows/book.yml` (one that keeps its own workflow lists the file under `[book]
  declined`), adds its stack's build and test steps after the Book's, and requires the AI-file owners' review in
  CODEOWNERS and the branch protection. A project without the fe-guides pack creates `docs/release-notes/` with a
  `.gitkeep` if it has none. A `CHANGED` `.claude/settings.json` moves `ref` to `v1.0.26` by hand.
- **Going to 1.7.24.** `book plan-check` (boilerplate defect D180) refuses code tied to no plan. Set `[plans]
  code_paths` to where the project's code lives (the default is `src/**`), and check the branch prefixes in
  `exempt_branches` match the ones the project uses. A project that declined `ci-local.sh` or the pipeline
  carries the `plan-check` step into its own copy by hand. A `CHANGED` `.claude/settings.json` takes the
  `SessionStart` hook (`session_status.py`, D179) by hand.
- **A `CONFLICT` is settled differently.** A Book file merged by hand that still differs from the
  Book's copy fails check-book's drift rule: carry the template's change, then move the project's
  change out as above, or keep it under `drift_accepted` with its reason until it moves.

**From a Book older than 1.7** — the move onto this plugin (1.3.0), the old names' stubs (1.5.0),
long-lived branches older than 1.4.0, and the whole 1.6 move: read
[`references/legacy-migrations.md`](references/legacy-migrations.md) first. A Book at 1.7 or later
skips it.

### 3. Apply, then carry over

```sh
python <template>/devtools/book.py upgrade --target . --apply
```

Then, on the branch, in reviewable commits:

1. the applied files: the tool stages the new files and the lock, and leaves the files it updated unstaged for
   review (`git diff`); stage those too, so the commit holds what the lock records. If its message says
   `book_version stays` because the installed version could not be rebuilt, fetch that version's tag into the
   template checkout (step 1) and run `--apply` again: a copy or an archive has no tags;
2. each `CONFLICT`: the template's change merged into the project's copy; say which side won where
   they disagree. Before 1.6, keep the project's stricter lines; from 1.6, a Book file that still
   differs fails check-book, so its change moves to a setting, `[book] declined` or
   `[book] drift_accepted` ([Book files the project changed](#book-files-the-project-changed));
3. going to 1.6, each `CONFIRM` step of the report's *1.6 move*, in its own commit where it writes
   files (`defects classify --apply`, `requirements import --apply`, `check-rules.py --write`);
4. the settings and document rules the tool never writes (above), each entry with its reason;
5. `book_version`: `--apply` stamps the new release only once no `CONFLICT` or `REMOVED` file is left. Until
   then it keeps the installed one and lists those files in `[book] pending_merge`, which the report and
   `book verify` name: take each off the list once merged (or its absence settled), **keeping `[book]
   pending_merge_for` as it is** (without it the next run lists every file again), run `--apply` again, and
   check `book_version` reads the new release.

A project improvement found on the way, which belongs in the template, is listed for the template,
never written into it from here.

### 4. Prove it

```sh
python devtools/book.py verify
python devtools/checks/run-self-tests.py devtools/factory/hooks
python devtools/checks/run-self-tests.py devtools/factory
python devtools/checks/run-self-tests.py devtools/checks
python devtools/checks/run-self-tests.py devtools/skills
```

`verify` reads READY (a `CONFIRM` line is a person's), and no suite skips a test or runs none.
Compare the test count with the base: a test class the project had must not disappear in the merge.
A failure is fixed on the branch, never skipped.

### 5. Hand over to review and ship

This skill ends here; it opens no pull request. Next, as the `upgrade-book` flow runs it:
**`/book:self-review` in a fresh context** (a subagent), then **`/book:ship`** — which checks the READY
verdict for HEAD, runs the local CI and opens the pull request only when the person asks. Hand ship what
its description needs: the release moved from and to, the report's counts, every conflict and how it was
resolved, and the settings added by hand. (An upgrade changes the files that steer the AI, so an owner
approves the pull request.)

## Report

Lead with where the project is: the release it moved from and to, and READY or not. Then:

- **Done:** files updated and created, conflicts merged, settings and rules added by hand.
- **For the person:** what needs their decision (a `DROPPED` file, a `REMOVED` one, an owner's
  approval), and what could not be checked.
- **For the template:** anything found that belongs in the template, one line each.

## What next

- Merged: the next project, one pull request each.
- A new check reports findings in the project's own code: `/book:self-review`, or `/book:raise defect`
  for a real defect.
- Something found belongs in the template: note it for the template's next release.
- **In a flow** (`/book:flow`): `upgrade-book` → `/book:self-review`, then `/book:ship`.
