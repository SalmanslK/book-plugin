---
name: plan
description: >
  In a Book repository, use before a feature gets code — "plan the Invoices module", "start the plan for §7".
  Starts the plan from docs/plans/_template.md: its FSD sections quoted, its project.md row, its Tasks in
  build order. A gap becomes a question, never a guess. Not for a feature already planned (edit its plan).
argument-hint: <feature or FSD section>
allowed-tools: Read, Grep, Glob
---

# /book:plan — a plan before the code

**Every feature gets a plan before it gets code**, and the FSD wins every conflict (`CLAUDE.md`,
*Features*). This skill writes the plan's first draft from the specification — never from what seems
likely — and stops for the person to approve it before any code is written.

*The Book's command is `book`: `python devtools/book.py <command>` from the project's root.*
*No Book here?* A repository without `devtools/book.py` has no Book: say this skill works only in a repository with a Book (`/book:setup` installs one, if the person wants it), and do nothing else.

## Must never

- guess a requirement. What the FSD does not settle is `[PROPOSED]` in the plan and a question in
  `docs/open-questions.md` (`/book:raise question`), with a recommendation;
- copy what the code or a generated doc will own once built: routes and request shapes are then
  `api-contracts.md`'s (until then §6 holds the draft, `/book:outline-api`), columns `database-erd.md`, error
  codes the FE guide (`docs/CLAUDE.md`, *Plans*);
- write code, or start a plan that already exists: look in `docs/plans/` and `project.md` Part 1 first,
  and edit the existing plan instead.

## 1. Find what the feature is

- `/book:check-sources` first if the FSD may have moved since the last snapshot: a plan from a stale
  revision is wrong on day one.
- **The FSD sections it claims**, from the highest revision in `requirements/fsd/` (`V15` is above `V9`).
  Read every one in full — `python devtools/book.py fsd-page "<heading>" --print` prints just that
  section's pages ([Reading the FSD](../fact-check/references/reading-the-fsd.md)) — with the tables and
  the wireframe notes, and list the ones it touches but does not own. A section a delta since that `V<n>`
  names is read from the newest `text.txt` among those deltas and cited `V<n> + delta <stamp>` (same reference). **A section or wireframe that
  cannot be read: say what was blocked and stop** — never plan around it.
- **What is decided already:** *Resolved* in `open-questions.md`, then *Answered, waiting for the FSD
  text* (decided, not yet in the FSD: cite the answer), the questions still open in its area,
  and the plans it depends on (their status lines and Tasks).
- **What is built that it should use:** `docs/system-overview.md`, `docs/architecture.md`, and the code
  where those name it.

## 2. Write the plan

**Check the branch first** (`git branch --show-current`): the plan goes on the feature's own branch
(`docs/CLAUDE.md`, *Which branch a doc change goes on*); on the wrong one, stop and offer to cut it:
`git fetch origin` then `git checkout --no-track -b feature/<KEY>-<n>-<feature-slug> <base_ref>` for a Jira-tracked
feature, else `feature/<feature-slug>` (`<base_ref>`: `python devtools/book.py config base_ref`).

Copy `docs/plans/_template.md` to `docs/plans/<feature-slug>.md` and fill it, deleting what does not
apply (an empty heading reads as an omission):

- **The status line:** `Not started`, the owner (ask), `FSD: §<n>`, `Checked against: FSD V<n>` (plus `+ delta <stamp>` where one was read), the FE
  guide (— until there is one), and what it depends on.
- **§1 What the FSD says:** cited by section, the constraining words quoted (limits, defaults, exact
  messages). Anything unsettled marked `[PROPOSED]`.
- **§2–§7:** only what the FSD and the architecture already decide; a load-bearing choice gets its case
  and what was rejected. **§6 API surface:** for a feature with screens, hand it to `/book:outline-api`.
- **§8 Open questions:** each gap with its Q id, raised with `/book:raise question`.
- **§9 Tasks:** every task in build order, each with the FSD § it delivers (the *FSD* column), its role (one of `[book] roles`, which `python devtools/book.py config --json book.roles` prints; by default `BE`, `FE`, `QA`, `BA`,
  `DevOps`), status `Not started`, and its Jira key if the project uses Jira; small enough that one pull request lands one.

Then **its row in `docs/project.md` Part 1**, in the right phase table, and regenerate the roll-up:

```
python devtools/checks/gen-task-rollup.py
python devtools/checks/check-book.py
```

## 3. Show it, then stop

Lead with: the FSD sections it covers, the questions it raised (with recommendations), the tasks, and
what it depends on. **The plan is a proposal until the person approves it.** Commit only when asked, on
the feature's own branch (`docs/CLAUDE.md`, *Which branch a doc change goes on*); departing from it later
is discussed first, and the plan changes in the same commit as the code.

## What next

- Screens to build: **`/book:outline-api`** for §6.
- Before the first code: **`/book:fact-check before-build`**, the tests each requirement owes; the Tasks
  cite their ids.
- Questions raised: chase them; **`/book:sync-sources`** when answers land.
- Approved: build task by task; **`/book:impact`** before the first pull request.
- **In a flow** (`/book:flow`): `new-feature` → `/book:outline-api`.
