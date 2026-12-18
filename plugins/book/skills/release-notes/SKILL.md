---
name: release-notes
description: >
  Use when a build needs its notes — "write the release notes for QA build 12", "what goes to UAT in this
  build". Drafts docs/release-notes/<env>-build-<n>.md (qa, uat or prod) from what merged since that
  environment's last build: features, fixed defects, known gaps, FE changes where the fe-guides pack is
  installed, and what to test; writes it on approval. Not for one person's summary (/book:write-for).
argument-hint: "<build number> [qa | uat | prod]"
allowed-tools: Read, Grep, Glob
---

You are writing **one build's release notes**: a dated snapshot of what that build delivered to one
environment, for the people who test it and, where the Book has the fe-guides pack, the front-end team. It is a record,
like the archive: **once merged it is never edited.** A later correction goes in the next build's notes.

**The environment** is the second argument: `qa` (the default), `uat` or `prod`. Its file is
`docs/release-notes/<env>-build-<n>.md`, and its range runs from **that environment's** last build, so QA's and
production's notes never share a start.

*The Book's command is `book`: `python devtools/book.py <command>` from the project's root.*
*No Book here?* A repository without `devtools/book.py` has no Book: say this skill works only in a repository with a Book (`/book:setup` installs one, if the person wants it), and do nothing else.
*The base branch is the project's `base_ref`: `python devtools/book.py config base_ref` prints it (`book init` set it from the base-branch answer). `<base_ref>` below is what it prints; the base branch is that name without `origin/`.*

**Your first deliverable is a draft, not a file.**

## Which sections this Book has

Every Book has the notes. The **Changes for the front end** section needs the fe-guides pack: read the packs with
`python devtools/book.py config --json book.packs` (a Book before v1.3.0 may lack `[book] packs`: then the pack is
installed when `devtools/checks/check-fe-guides.py` exists). **Without it, leave that section out** and say so in one
line under the draft — never write *None* for a section the Book cannot fill. A Book before 1.7.25 has no
`docs/release-notes/` folder or owner row: say `/book:upgrade` brings them, and stop.

---

## Step 1 — Fix the range

The build is `<n>`, given by the person (`/book:release-notes 12`, `/book:release-notes 3 uat`). The range is
**the last build of that environment → the commit this build deploys**:

- **The last build of the environment:** the commit the previous `docs/release-notes/<env>-build-<n-1>.md` names
  in its header; else a tag (`git tag --list "<env>-*"`), or the commit the environment runs now — for `qa`,
  `python devtools/book.py deploy status --target qa` with the deploy pack (it says when it is the ledger's
  record, not a live read; `/book:deploy` itself reaches DEV and QA only). For `uat` and `prod` nothing here reads
  the server: **ask.** Never guess a start.
- **This build:** the commit the person names, else `<base_ref>` after `git fetch`. State both
  commits in the header. The commit deployed is this one plus the notes' own merge, which adds only
  the notes.
- No earlier notes for this environment: this is its first build. Say so, and ask whether to cover everything merged
  or a start the person names.

## Step 2 — Gather, from the owners only

| Section | Read from |
|---|---|
| **Features** | `docs/project.md` Part 1 rows and each plan's Tasks whose status moved in the range (`git log -p <from>..<to> -- docs/project.md docs/plans/`) |
| **Fixed defects** | ids that moved to *Fixed* in `docs/defects.md` (or into its archive) in the range |
| **Known gaps** | defects still open, and questions still open in `docs/open-questions.md`, that touch a feature in this build |
| **Changes for the front end** (the fe-guides pack only) | `git diff <from>..<to> -- docs/api/api-contracts.md` (routes, fields, permissions added, changed or removed) and the guides in `docs/fe-integration-guides/` that changed. No `api-contracts.md` (only the dotnet pack generates it): say so, take API changes from the changed guides and plans or ask, and never write "None" from a missing file |
| **What QA should test** | each feature's requirement rows — the register, `docs/requirements/<module>.md`, in a Book from 1.6, else `docs/Audit/spec-traceability.md` (the requirement, and the test that proves it) — each fixed defect's row, and `docs/qa-artifact-test-suite.md` rows if the Book has one |

Merge commits and their pull request titles help you find things, but **a feature or fix is listed only
when its owner document says so.** A commit message is not a status.

## Step 3 — The draft

```
# <ENV> build <n> — <date>

**Build:** <to commit> · **Since build <n-1>:** <from commit> · **Base:** <branch>

## What is new
## What is fixed
## Known gaps
## Changes for the front end
## What to test
```

- Plain words a QA engineer and the FE team read without the repository: say what each id is (`D12 —
  a saved filter was lost on refresh`), never a bare id or file path.
- Each line names its evidence (the plan, the defect row, the contracts diff) in the draft you show;
  keep only the reader-facing text in the file.
- A section with nothing in it says *None in this build*. Never leave one out — except the front-end section in a
  Book without the fe-guides pack, which has none to write.
- Nothing secret or personal: no credentials, hosts, customer data or people's emails.

Show the draft and **stop for approval**.

## Step 4 — Write it, on approval

- **Where:** a `chore/docs-release-notes-<env>-<n>` branch cut from the base with `--no-track`, holding only
  this file (the rule is in `docs/CLAUDE.md`, *Which branch a doc change goes on*). Check the branch
  before writing.
- **What:** `docs/release-notes/<env>-build-<n>.md`, exactly the approved draft. A file for that build
  already merged is never rewritten: say so and stop.
- **Verify:** `python devtools/checks/check-book.py`.
- **Land it:** `/book:commit`, then `/book:ship` — the push and the pull request only when the person
  asks. The notes merge before the build is deployed (a QA build; a UAT or production build's notes may follow its deploy).

## What next

- The FE guides changed in this build (fe-guides pack): **`/book:publish-guides`**, so the Drive copy matches.
- A short summary for a PM or the client: **`/book:write-for <reader>`**.
- A gap found while writing that has no defect or question yet: **`/book:raise`** the day it is found.
- **In a flow** (`/book:flow`): `qa-build` → `/book:deploy` (once the notes are committed and shipped).
