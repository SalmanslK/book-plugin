---
name: baseline
description: >
  Use after /book:setup on a project that already has code or an FSD — "baseline the docs", "write the docs this
  project would have had". Finds the owner documents that are missing or still skeletons and drafts them from the
  FSD, else from the code; never overwrites a document that has content. Shows each for approval. Not for code
  against docs (book:check-docs).
argument-hint: "[module or folder to limit it to]"
allowed-tools: Read, Grep, Glob
---

# /book:baseline — the docs the project would have had, written once

A project that adopts the Book after it has code has skeleton documents and no history. This skill writes the
**starting point** from what exists, so later work (`/book:plan`, `/book:progress`, `/book:fact-check`) has
something true to stand on. **It fills gaps and stops there:** a document with content is kept, whoever wrote it.

*The Book's command is `book`: `python devtools/book.py <command>` from the project's root.*
*No Book here?* A repository without `devtools/book.py` has no Book: say this skill works only in a repository with a Book (`/book:setup` installs one, if the person wants it), and do nothing else.
*The base branch is the project's `base_ref`: `python devtools/book.py config base_ref` prints it. A baseline is a general refresh, so it goes on a `chore/docs-baseline-<slug>` branch cut from it with `--no-track` (`docs/CLAUDE.md`, *Which branch a doc change goes on*).*

## Must never

- overwrite or reword a document that has content, or touch `requirements/`, generated docs or `docs/archive/`;
- write a claim the sources do not show. What the FSD or the code cannot explain is a **question**
  (`/book:raise question`, with a recommendation), never a guess;
- mark a task `Built` (that is `/book:progress`, from what merged), or invent a plan for work not yet built;
- settle a disagreement between the FSD, a plan and the code: list it for `/book:check-docs` or `/book:fact-check`.

## 1. Inventory, read-only

Say what you found before writing anything:

- **The sources, in order of authority:** the FSD (highest `requirements/fsd/… V<n>`, read per
  `book fsd-page "<heading>" --print`), then the answered questions, then plans and docs that already have content,
  then **the code** — entry points, modules, tests, the README, `git log` for what exists. No FSD
  (`requirements/read-me.txt` says so): the code is the source, and every claim from it is marked `[INFERRED]`.
- **Each owner document**, from `.claude/book/rules.md` (*Where knowledge lives*) and the project's `CLAUDE.md`:
  **filled** (content, no FILL slot) → kept; **skeleton** (a FILL slot or nothing under its headings) → to write;
  **missing** → to write only if the Book's owner table says the project needs one.
- **Plans in another folder** (`docs/superpowers/plans/`, `docs/design/`, a wiki export): the rollup and the checks
  read `docs/plans/` only, so each one is **copied** there as a draft (the original stays, and the copy's first line
  says which is current), and shown for approval like any other draft.
- **Features the code has and `docs/plans/` and `docs/project.md` do not.** Match code to existing plans by module and
  FSD section first; a feature already planned, even partly built, is not a gap. Unsure: ask.

A project the Book already carried (plans, ledgers, register in use) comes back almost empty: say
"nothing to baseline" and list the few gaps.

## 2. Draft, then stop

Per gap, one draft, with its sources named:

| Document | Written from | Notes |
|---|---|---|
| `docs/system-overview.md` | the FSD's purpose and vocabulary, else the README and code | what the product is, its terms, users and flows |
| `docs/architecture.md` | the code's real layout and its tests | what **is**, with the *why* only where a doc or comment gives it; else a question |
| `docs/project.md` Part 1 + one plan per built feature | the FSD section, else the code | plan from `docs/plans/_template.md`; §1 says what the FSD says, or what the code does `[INFERRED]`; tasks for what is **built** are `Built` with no PR; unbuilt FSD work is `Not started`. A built feature the project does not want a plan for yet gets the row only, `— (pre-Book)` in its Plan cell |
| the requirements register | `/book:fact-check <module>` | with an FSD only; without one the register is not written |
| `docs/open-questions.md` | every behaviour nothing explains | one question each, with a recommendation |
| `docs/defects.md` | code that contradicts the FSD | through `/book:raise`, as one batch |

Show **every draft and stop.** The person approves, edits or drops each; write only what is approved.

## 3. Write what is approved

Branch as above. One plan per file, the project row in `project.md`, then
`python devtools/checks/gen-task-rollup.py` and `python devtools/checks/check-book.py`. Report: what was written,
what was kept as it was, the questions and defects raised, and what could not be read (a source you could not open is
named, never skipped silently). Commit only when asked.

## What next

- Drafts approved and written: `/book:commit`, then `/book:ship`; its pull request opens only when the person asks.
- A module with an FSD section: `/book:fact-check <module>` for its register.
- A disagreement listed: `/book:check-docs`, or `/book:raise` for a defect or question.
- Then the first real feature: `/book:plan`.
