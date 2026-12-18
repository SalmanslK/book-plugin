---
name: check-docs
description: >
  Use when the docs and the code may disagree and it is not known which is wrong — before a release,
  after a run of merges, or when a branch that changed docs/ is about to open its PR. Audits both ways,
  reports with evidence and stops for approval. Not for refreshing docs from code already trusted
  (book:update-docs), nor docs against each other (book:check-consistency).
allowed-tools: Read, Grep, Glob
---

You are auditing whether this repository's **code and its documentation agree**.

This is not a documentation refresh. **Neither side is presumed correct.** Code
carries bugs, half-finished work and things nobody meant to keep; documentation
carries yesterday's design, tomorrow's intention, and decisions that were reversed
in a chat thread. The job is to find where they disagree, work out which one is
wrong, and say so with evidence.

**Your first deliverable is a report, not a commit.**

*The Book's command is `book`: `python devtools/book.py <command>` from the project's root.*
*No Book here?* A repository without `devtools/book.py` has no Book: say this skill works only in a repository with a Book (`/book:setup` installs one, if the person wants it), and do nothing else.
*The base branch is the project's `base_ref`: `python devtools/book.py config base_ref` prints it (`book init` set it from the base-branch answer). `<base_ref>` below is what it prints; the base branch is that name without `origin/`.*

---

## What counts as documentation here

**Only what we write and maintain:**

| | |
|---|---|
| `docs/system-overview.md` | what the product is |
| `docs/architecture.md` | how we build |
| `docs/project.md` | where we are — features, requirements history |
| `docs/open-questions.md` | every BA question, open and answered |
| `docs/defects.md` | every open defect, and a one-line entry per fixed one |
| `docs/plans/*.md` | one design per feature |
| `docs/fe-integration-guides/*.md` | how the front end calls each built module, and what every module does the same way |
| `docs/api/fe-api-coverage.md` (fe-guides pack) | the endpoints the front end requires, and whether we have them |
| `docs/qa-artifact-test-suite.md`, and, with the deploy pack, `docs/e2e-testing.md` and `docs/dev-smoke-test-suite.md` | which QA cases and checks our tests prove |
| `docs/api/api-contracts.md`, `docs/database-erd.md` | **generated** — compared, never edited: a mismatch is fixed by regenerating, or in the generator |
| `CLAUDE.md` | the rules |
| `README.md`, `devtools/README.md`, and `database-scripts/README.md` where the stack has one | how to run it |
| Code comments (XML doc comments, in the dotnet pack) | they make claims too, and they go stale |

**`requirements/`** is *read-only* (the project's `CLAUDE.md`): evidence in this audit, often the
deciding evidence. If the code contradicts the FSD, the finding is against the code or
against a question in `docs/open-questions.md`, never against the PDF.

`docs/archive/` is historical by definition. Do not report it as stale; check only
that it is still marked as superseded.

---

## Phase 1 — Discovery

Read, do not assume. The point of the audit is that memory and documentation are
exactly the things under suspicion.

**Scope first — it decides how much of the below is read:**

| Asked about | Read |
|---|---|
| A module or feature | Its plan, its FE guide, its rows in the owning docs; its feature folders across the layers, its endpoints, configurations and migrations, its tests — and the cross-cutting mechanisms it goes through, at the point it uses them |
| A change — a branch, "DEV minus QA", a run | `git diff --name-only <base_ref>...HEAD` (plus `git status` for uncommitted work); the changed code and the docs that describe it, both ways; `/book:impact`'s map (`book impact <paths>`) for which docs those are |
| The whole repository | Everything below |

State the scope in the executive summary. **Run
`python devtools/checks/check-book.py` first** — broken links and anchors are its
findings, not this audit's.

**Code** (the whole-repository list) — where the stack's own `CLAUDE.md` files put it; in the dotnet pack: aggregates and value objects in `Domain/Features/`, marker interfaces in
`Domain/Abstractions/`, commands, queries and handlers in `Application/Features/`,
ports in `Application/Abstractions/`, endpoints in `API/Endpoints/`, EF
configurations and repositories in `Persistence/`, interceptors, migrations and the
model snapshot, `database-scripts/seed/`, external implementations in
`Infrastructure/`, options and pipeline wiring in `API/Configuration/`,
`Directory.Packages.props`, `bitbucket-pipelines.yml` or `.github/workflows/*.yml`, `Dockerfile`, `compose*.yaml`,
`appsettings*.json`.

**Tests:** the folders `tests/CLAUDE.md` names (in the dotnet pack: unit tests for domain rules,
architecture tests for the guardrails, integration tests for anything touching a database). Read
their names: they often state intended behaviour more plainly than comments.

**Documentation:** the files listed above, in full.

---

## Phase 2 — Compare

**Read `references/comparison-checklist.md`** and work through it. It lists what to
compare, where drift does the most harm, and the rule about measuring numbers rather than
carrying them forward — with the tool that prints each count.

**FE guides are `/book:check-guides`'s.** For a guide, run it (or cite its last report) rather than
comparing the guide by hand here.

---

## Phase 3 — Classify every mismatch

| Type | Meaning | Usual action |
|---|---|---|
| **A** | Documentation right, code wrong | Change the code |
| **B** | Code right, documentation stale | Change the documentation |
| **C** | Both unclear or self-contradictory | Needs a decision |
| **D** | Code, documentation and tests all disagree | **Escalate — never resolve silently** |
| **E** | Implemented, documented nowhere | Add documentation |
| **F** | Code does something no requirement or decision explains | Flag; do not rationalise it |

---

## Phase 4 — Weigh the evidence

In this order. When a higher source contradicts a lower one, **say so** rather than
quietly picking a winner.

1. **The FSD.** It wins every conflict; where it is silent or contradicts itself,
   *Which document wins* (the project's `docs/open-questions.md`) says what
   decides.
2. **Answered questions in `docs/open-questions.md`.** An answer with a date settles the
   matter and outranks any design written before it.
3. **A feature plan's decisions** — the design as built, each with its *Why*. How
   the code came to depart from an earlier design is in `docs/archive/plans-history.md`.
4. **Integration and architecture tests.** They run against a real database and a
   real host, so they are strong evidence of intended behaviour.
5. **The domain and application code**, where it is consistent with itself.
6. **Database constraints and migrations.**
7. **Unit tests.**
8. **Code comments**, which are assertions and can be false — a comment can claim a foreign key that
   does not exist.
9. **Historical notes.**

**Never invent a requirement.** If a behaviour exists and nothing explains why,
that is Type F, not an opportunity to write a rule that matches the code.

**Do not delete history — archive it.** Correct the current statement in place and
move the old one, verbatim, to the matching file in `docs/archive/` (see
`docs/CLAUDE.md`). What must not survive is history *presented as current*.

---

## Phase 5 — Risk

**Critical** — anything that leaks or corrupts data across tenants, a wrong
authorization rule, an API contract mismatch, incorrect database documentation
someone would act on, a deployment instruction that would fail or destroy data.

**High** — a business rule implemented differently from the FSD, wrong validation,
wrong status transitions, a feature plan that misdescribes what shipped.

**Medium** — architecture documentation that no longer matches the layout,
terminology drift, an incomplete flow.

**Low** — formatting, duplication, wording.

---

## Phase 6 — Report, then stop

Deliver:

**1. Executive summary** — totals by risk and by type, and how many need a human
decision rather than an edit.

**2. The findings table.**

| ID | Area | Documentation says | Code does | Tests say | Type | Source of truth | Action | Confidence |
|---|---|---|---|---|---|---|---|---|

**3. Per finding**, with file paths and line numbers on both sides, the conflict
stated in one sentence, the recommendation, the reason, and a confidence of High,
Medium or Low.

**4. The synchronisation plan**, grouped into *code changes*, *documentation
changes*, and *needs a decision*.

**5. A decision list** — `AUD-001 → Update Code`, one line each.

**Then stop.** Do not begin changing things. A trivially obvious Type B — a stale
test count, a renamed file — may be fixed in passing and listed as done, on the
branch Phase 7 names (check it first); anything
touching behaviour, contracts, schema or a business rule waits for approval.

---

## Phase 7 — Apply what is approved

**Where the edits go.** Doc changes as
docs/CLAUDE.md, *Which branch a doc change goes on* says — check the branch before the first edit.

**Code changes are never made here.** An approved Type A finding (the code is wrong) goes to
`/book:raise defect` — the row comes first, the day it is confirmed (the Book's rules, *Defects*) — and
is fixed later through the `fix-defect` flow, on its own branch. This phase applies doc changes only.

**Documentation changes** describe only what the code, schema, contracts, tests and
configuration actually do. Do not write intent as though it were behaviour.

A change to a `CLAUDE.md` is proposed only (an owner approves it), and `.claude/book/*.md` is never edited.

The house rules bind it: *one topic, one owner* (the project's `CLAUDE.md`),
*no new file* (the project's `docs/CLAUDE.md`), *a question to `open-questions.md`* (the project's `CLAUDE.md`).

Afterwards, verify in proportion to what changed, and report the numbers rather
than asserting success:

- **Always:** `python devtools/checks/check-book.py`.
- **A source file changed** (a comment included): the stack's build (`dotnet build` in the dotnet pack).
- **Code behaviour changed:** the tests CLAUDE.md's
  *Building and testing* (the project's `CLAUDE.md`) names for it —
  the touched feature's, or the full suite when the change is cross-cutting.

Docs-only changes need no test run.

---

## The rule that matters most

**Analyse first. Change later.**

An audit that quietly edits until everything matches has destroyed the evidence
that anything was ever wrong. Being right about *which* side was wrong is the
entire value of the exercise.

---

## What next

- Approved Type A findings: `/book:raise defect` (one batch), then each fix through the `fix-defect` flow.
- Approved doc fixes outside a work branch: `/book:commit` on the `chore/docs-<slug>` branch, then
  `/book:ship`; its pull request opens only when the person asks (CLAUDE.md, *Git*).
- An FE guide changed: `/book:publish-guides`. Requirement text in doubt: `/book:check-sources`.
- **In a flow** (`/book:flow`): `docs-health` → `/book:update-docs`; `qa-build` → `/book:check-guides`.
