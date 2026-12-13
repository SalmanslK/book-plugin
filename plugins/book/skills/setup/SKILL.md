---
name: setup
description: >
  Use to set up the Book in any repository, or to check one is ready — "set up the Book here", "verify
  the Book". Fetches the pinned release if needed, asks for every answer, runs `book init` and
  `book verify`, and reports READY, READY WITH GAPS or NOT READY. Not for upgrading (book:upgrade).
---

# /book:setup — a Book that is set up, or a list of what is not

**A script does the checking; this skill asks and decides.** `book verify` and
`book init` (`devtools/factory/book.py`) do the mechanical work. This skill gathers the answers
only a person can give, puts each one into the parameter file, and reports what the script found.
Nothing is guessed: an answer the person has not given stays an empty string, which leaves a
`<!-- FILL -->` slot that verify reports as `TO FILL`.

*The Book's command is `book`: `python devtools/book.py <command>` from the project's root.*

## Must never

- overwrite or "tidy" existing content — plans, ledgers, guides, `project.md` rows, snapshots;
  init reports an existing path as `KEPT` and leaves it, and upgrade writes only template files the
  project never changed;
- edit or delete anything already in `requirements/`;
- read, print or copy a private settings file, a credential store, `.env` or `~/.ssh` — verify
  reports private settings by key name, *set* or *not set*, and nothing else;
- put a token, an account password, a person's email or a home-folder path in the repository;
- create, rename, trash or share a Drive folder or Doc; post to Jira, the Git host or the FSD; change
  branch protection — say what a person must do instead;
- set the guard to `warn`, edit `settings.local.json`, point `core.hooksPath` anywhere but
  `.githooks`, or skip hooks;
- commit to a protected branch — work on `chore/book-setup-<slug>`, cut from the base with `--no-track`;
- download anything but the Book release named in step 0, from anywhere but its repository, or before
  the person says yes; or leave the downloaded copy behind;
- delete a branch, or a file this run did not create;
- report a check that could not run as passed — `COULD NOT CHECK` is written as it is.

## Steps

### 0. A repository with no Book yet: fetch the Book

**The Book release this plugin installs:** `v1.7.29`, from `https://github.com/SalmanslK/book-boilerplate`, at commit `e112ac73462bfc448f77e46030195a3a64c6e3d2`, whose tree (the checksum of every file in it) is `838898dd65b08837b9b6a0a81a13985c8bf188ce`. Both are pinned in the download itself: it asks for that one commit by its id, and stops if the commit or the tree it receives is different.

If `devtools/book.py` is there, the repository has a Book: go to step 1. If it is not, the Book's command
comes from that release, once:

1. Check what it needs, and stop with what is missing: `git --version`, and `python --version` 3.11 or later. Say the Book runs on any language: its core needs nothing else.
2. Say what will happen — one download of the Book release above into a temporary folder outside the
   repository, removed at the end — and wait for the person's yes. A person who has a copy of that
   release already (behind a proxy, say) names its folder: that folder is `<template>`, nothing is
   downloaded, and nothing of theirs is deleted.
3. Make the folder and fetch the release into it:
   ```sh
   python -c "import tempfile; print(tempfile.mkdtemp(prefix='book-template-'))"
   git init --quiet "<folder>/book"
   git -C "<folder>/book" fetch --quiet --depth 1 https://github.com/SalmanslK/book-boilerplate e112ac73462bfc448f77e46030195a3a64c6e3d2
   git -C "<folder>/book" checkout --quiet --detach FETCH_HEAD
   git -C "<folder>/book" rev-parse HEAD "HEAD^{tree}"
   ```
   The fetch names the commit, not a tag, so nothing else can arrive. The two ids `rev-parse` prints must be the
   commit and the tree named above. If either differs, stop, delete `<folder>`, say so, and install nothing (a
   copy the person names is checked the same way).
   From here `<template>` is `<folder>/book`, and the Book's command is
   `python <template>/devtools/book.py`. Step 1's verify waits until init has installed the Book.
4. Go on with step 2. After step 4's init — **or on any stop after this step** (a refused commit or tree, a failed
   init, the person stopping part-way) — delete `<folder>` and say so: `rm -rf "<folder>"`, or in
   PowerShell `Remove-Item -Recurse -Force "<folder>"` (git marks some of its files read-only, which a plain
   delete skips). Check it is gone.

### 1. Verify first, always

```sh
python devtools/book.py verify
```

Read-only. One line per element (`OK`, `MISSING`, `WRONG <why>`, `TO FILL <slot>`,
`COULD NOT CHECK <why>`, `N/A`), then the existing checks it calls, then a verdict. From Book 1.7.13 it
takes seconds: the self-test suites are N/A there (the local CI runs them; `--self-tests` runs them too). An
older Book runs them (about 20 minutes) and cannot say READY with `--no-self-tests`.
If the verdict is **READY**, say so and stop at *What next*. **A Book that exists but is not READY**
(`READY WITH GAPS` or `NOT READY`): skip steps 2–4 — never ask the answers again or re-run init on it —
and go to step 6 with verify's lines as the punch list. Steps 2–4 are for a repository with no Book. For another repository, run that
repository's own copy of the command — only its own run can say whether its private settings are set.

### 2. Greenfield or brownfield

Ask which, unless it is plain: a repository with no `CLAUDE.md` and no `docs/` is greenfield.

| | Greenfield (new repository) | Brownfield (existing repository) |
|---|---|---|
| Files | init copies the template's files and writes skeletons | init creates only what is missing; everything present is `KEPT` and its findings become a punch list |
| Owners | from the template | `check-book.py` lists unowned documents; propose an owner or a move to `docs/archive/` for each, and the person approves each one |
| History | empty archive files | dated logs in live documents move to the archive through `/book:trim`, one approved change at a time |
| `requirements/` | folders, read-mes, the index; the first FSD filed as V1 | existing documents filed as snapshots **as they are** — no renames of tracked files |
| Hooks and guard | switched on at init | switched on **last**, after the clean-up, so the guard does not refuse it; then a full verify |
| Pace | one setup pull request | staged, one pull request each: (1) hygiene files, (2) owners and archive, (3) requirements index, (4) hooks on |

### 3. Ask for each answer

Ask in plain words, one at a time, and write each into `book.toml` at the repository root under
`[book]` (init refuses a file that lacks any of them but `packs`, which defaults to `[]`):

| Key | Ask |
|---|---|
| `name`, `slug`, `env_prefix` | The product's name in PascalCase (dotted parts allowed: `Example.Shop`), its lower-case slug, its environment-variable prefix (`EXAMPLE_`) |
| `title` | The product's title as the documents' headings carry it (`Example Shop`): letters, digits, spaces, dots and hyphens |
| `stack` | `none` for any language (the core alone), or `dotnet` or `pytest`, whose stack packs add that stack's code rules and checks. **`dotnet` is one layout** (`src/<Name>.API`, `src/<Name>.Persistence`, `src/*.Application`, `tests/`): a .NET project laid out otherwise, and every other language, takes `none` and names its build and test in `[commands]`. A Python project's `requirements/` is the Book's read-only folder for the client's documents, not `requirements.txt`: they do not conflict |
| `mode` | `greenfield` or `brownfield` (step 2) |
| `packs` | Which optional packs: `deploy` (DEV/QA deploys over SSH), `bitbucket` (the pipeline, for a repository on Bitbucket) or `github` (the Actions workflow, for one on GitHub; never both), `fe-guides` (FE integration guides and their Drive copy). A list, `[]` for none. Without a pack its skills stop with "pack not installed" |
| `code_dirs` | The folders the project's code lives in, from the repository root, as a list: `["src"]` (the default, and what it means to leave it out), `["app", "lib"]`, `["backend/service"]`. A branch that changes them is tied to a plan, and `book impact` reads them as source. A project with no code folder yet leaves the default |
| `base_branch`, `protected_branches` | The integration branch, and every branch reached only by promotion |
| `git_host`, `ci_live` | Bitbucket, GitHub or another host; whether CI runs today (if not, the local CI gate is required) |
| `owners` | The AI-file owners. Before init there is no `devtools/book.py`, so `book pr whoami` cannot run yet: write the ids the person already has, else `[]`, which on Bitbucket or GitHub leaves a `FILL` slot. After init, verify lists that slot; **each owner runs `python devtools/book.py pr whoami` themselves** and gives their account id, and this skill writes it into `[ai_files] owners` in `devtools/factory/factory.toml`. On another host `[]` stays: say owner approval is then not enforced (`book ai-files` and `book pr` work on Bitbucket and GitHub). Written `owners = [{ name = "A Person", account_id = "<id>" }]`, one table per owner, or `[]` |
| `jira_site`, `jira_key` | The Jira site and project key; `jira_site = "none"` for no tracker (Book 1.7.13 and later; empty means "not yet" and leaves a slot) |
| `fsd_label`, `fsd_link` | The FSD's label in the index (`FSD`) and its live Google Doc link |
| `fe_drive_folder_id` | With `fe-guides` only: the FE team's **existing** Drive folder, from its link — never created here; else `""` |

Write the types as TOML has them — `init` refuses a string where a list or a boolean belongs:

```toml
[book]
name = "Example.Shop"
title = "Example Shop"
slug = "example-shop"
env_prefix = "EXAMPLE_"
stack = "none"
mode = "greenfield"
packs = ["bitbucket", "fe-guides"]   # on GitHub: packs = ["github", "fe-guides"] and git_host = "github"
code_dirs = ["src"]
base_branch = "dev"
protected_branches = ["dev", "qa", "main"]
git_host = "bitbucket"
ci_live = false
owners = [{ name = "A Person", account_id = "<id>" }]
jira_site = ""
jira_key = ""
fsd_label = "FSD"
fsd_link = ""
fe_drive_folder_id = ""
```

Also ask, and record in `devtools/factory/factory.toml` (and the requirements index) after init rather than in `book.toml`: the other requirement
sources and their links (`requirements/read-me.txt`; a source delivered as files, with nothing to fetch,
goes under NO LIVE LINK and needs no read-me), the snapshot folders besides the FSD
(`[requirements.sources] snapshot_dirs`), the phase-table columns and the open-question recommendation
heading if they differ from the defaults (`[book] phase_columns`, `[book] recommendation_heading`), whether the project is multi-tenant (`[book] scoping_word`, the word its scoping uses; blank if not), the exact tracker paths for
`[guard] read_only_maintained`, the weekly capture day (`[requirements.sources] capture_day`, Friday by
default), DEV and QA targets (`[deploy]`, with the `deploy` pack only; DEV and QA only), and the modules
(`[[modules]]`). `book.toml` holds no secret, and leaves with the setup pull request, or is deleted
once the person agrees it served its purpose.

### 4. Init

On a work branch cut with `--no-track` (a repository with no commit yet has no base: its first branch is
`chore/book-setup-<slug>`, and the base branch is made from it when it is first pushed):

```sh
python devtools/book.py init --params book.toml
```

With the release fetched in step 0, or any other template copy, run the template's copy into this
repository instead: `python <template>/devtools/book.py init --params book.toml --target .`.

It copies the template's files with the names replaced, writes skeletons with `<!-- FILL -->` slots,
keeps empty folders with `.gitkeep`, stages exactly what it created, switches the hooks on
(greenfield), regenerates the rules table, then runs verify. Running it again is safe, as it creates
nothing that exists (this skill still does not re-run it on an existing Book). Init writes the template version into `factory.toml`
`book_version`, which upgrade reads.

### 5. Upgrade, when a newer template is out

Not here: **`/book:upgrade`** takes a Book to a newer template (the drift report, the person's call on
each conflict, the apply, verify, review and the pull request). Say so, and stop at verify.

### 6. Report

Lead with the verdict. Then, grouped for the person:

- **What a person must do** — every `TO FILL`, and every `CONFIRM` line (for example the AI-file owners as
  default reviewers on the base branch, in the Git host's settings);
- **What is wrong** — every `MISSING` and `WRONG`, each with the owner document or skill that fixes it;
- **What could not be checked** — every `COULD NOT CHECK`, with what would let it run (`git fetch
  origin`, the self-tests, that repository's own run).

In brownfield, turn the `WRONG` lines into the punch list for the next stage; never fix existing
documents in this run. Show what init staged (`git status --short`); on the person's yes, land it with **`/book:commit`**, then
**`/book:ship`**, which opens the pull request only when the person asks.

## What next

- **A brownfield project that is READY or READY WITH GAPS** — `/book:baseline` writes the docs it would have had from its FSD, else its code.
- **READY** — start real work: a feature's plan (`/book:plan`) and its row in
  `docs/project.md`; `/book:check-sources all` before the first estimate.
- **READY WITH GAPS** — fill the slots verify lists (the FSD link and V1 snapshot, the owners, the
  Drive folder), then verify again.
- **NOT READY** — work the list from the top, one pull request per stage, and verify after each;
  the verdict should rise each time.
- **In a flow** (`/book:flow`): `new-project` → `/book:check-sources`.
