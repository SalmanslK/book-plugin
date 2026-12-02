---
name: fact-check
allowed-tools: Read, Grep, Glob
description: >
  Use when asked whether the code matches the FSD, whether a plan captured everything it requires, or to
  build the requirements record (the register in a 1.6 Book) — before a release, after a module is Built, or
  `before-build`, to list the test each requirement owes. Not for a branch review (book:self-review) or
  docs against code (book:check-docs).
argument-hint: "[module | all | before-build <module>]"
---

You are auditing whether **the FSD, the plan and the code say the same thing**,
and whether that can be *shown* — requirement by requirement, with a file and
a line on every claim. This is a **compliance and traceability audit**, not a
code review: quality, performance, style and security are someone else's
skill unless they change what the FSD asked for.

**The FSD is immutable here. It wins every conflict, and this skill never edits
it.** Everything this skill writes goes under **`docs/Audit/`** and, in a Book from 1.6,
the requirements register **`docs/requirements/`** — nowhere else (the one exception: `before-build`
adds requirement ids to the plan's Tasks, step 4).

## Which record: the register or the old matrix

| The Book | The requirement rows go in | Report and findings |
|---|---|---|
| **From 1.6** — `docs/requirements/` exists | **The requirements register**: `docs/requirements/<module>.md`, one per module, the table `\| Id \| FSD \| Requirement \| Plan task \| Tests \| Status \| Verified at \| Note \|` and an *Untraced behaviour* table `\| Id \| Code \| What it does \| Status \| Note \|`; long evidence in `docs/requirements/evidence/<module>.md`. The rules: `.claude/book/docs.md`, *Requirements register* | `docs/Audit/spec-compliance-audit.md`, `docs/Audit/spec-audit-findings.md` |
| **Before 1.6** — no register | The matrix, `docs/Audit/spec-traceability.md` ([templates](references/audit-templates.md)) | the same two files |

In a 1.6 Book `docs/Audit/spec-traceability.md` is a retired one-line stub: **never write rows to it**. A
1.6 Book whose matrix still holds rows and has no register is converted first (`/book:upgrade`, `book
requirements import`): say so and stop. In the register, new ids take `[requirements] id_prefix`
(`python devtools/book.py config requirements.id_prefix`); an id already there — a converted `PLN-…` one
too — is kept. *FSD* is the section and the versions (`§2.7.1 · V11–V15`); *Verified at* is `<commit>
<date>`; `python devtools/checks/check-book.py` holds the shape and the statuses.

**Evidence or UNVERIFIED.** Never "implemented", "covered" or "compliant" from a
related feature existing, a plan saying so, or a comment claiming it.

**An unreadable FSD section means no audit of that module.** If a module's
section cannot be read — no PDF, an extraction refused or garbled past citing —
write no rows for that module, finish the modules that could be read, and open
the report with which module was not audited and why. No PDF at all: stop before
anything is written and tell the person. One unreadable requirement in an
otherwise readable section is `UNVERIFIED` with the reason.

*The Book's command is `book`: `python devtools/book.py <command>` from the project's root.*
*No Book here?* A repository without `devtools/book.py` has no Book yet: say so, offer `/book:setup`, which installs one, and do nothing else.

---

## Inputs, and where they are

| | Where | Read it how |
|---|---|---|
| **FSD** | `requirements/fsd/… - V<n>.pdf` — **highest `n` numerically**, plus any delta since it (`requirements/fsd/deltas/`) | `book fsd-page "<heading>"` locates the section's pages ([`references/reading-the-fsd.md`](references/reading-the-fsd.md)); print only those. A section any delta since it names reads from the newest `text.txt` among them and is cited `V<n> + delta <stamp>`. Quote section numbers **and** heading text |
| **Plan(s)** | `docs/plans/<feature>.md`; find them through `docs/project.md` Part 1 (Feature → FSD § → Plan → Status) | §1 *What the FSD says*, §2 decisions, §8 open questions, the *Why* lines in the design sections, and the Tasks marked `Moved` or `Dropped` are the load-bearing parts; build history is in `docs/archive/plans-history.md` |
| **Answered questions** | `docs/open-questions.md` — a dated BA answer outranks any plan text written before it | *Resolved* holds one line per answered question, by topic — the rule in force; the full record is `docs/archive/questions-resolved.md`. `project.md` Part 3 (latest) and `docs/archive/requirements-history.md` (earlier) for what moved between FSD revisions |
| **Code** | Where the stack's own `CLAUDE.md` says the code lives — in the dotnet pack, `Domain/Features/`, `Application/Features/<Feature>/` (commands, queries, validators, errors), `API/Endpoints/`, `Persistence/` | Trace the path: entry point → handler → domain → storage |
| **Tests** | The test folders `tests/CLAUDE.md` names (the dotnet pack: unit, architecture, integration) | A test is evidence only if it exercises the behaviour named in the requirement |
| **Existing record** | The register (`docs/requirements/`) or, before 1.6, the matrix; and `docs/Audit/`'s report and findings | Update, never recreate |
| **Adjacent owners** | `docs/defects.md`, `docs/qa-artifact-test-suite.md`, `docs/api/fe-api-coverage.md`, `docs/open-questions.md` | **Reference by id; never restate or re-log** |

**Where the writes go.** A standalone audit is a general refresh
(docs/CLAUDE.md, *Which branch a doc change goes on*) — check the branch before the first write.

**Audit a commit, not a working tree.** Record it as `<base_ref>@<sha>`
(`git rev-parse --short <base_ref>`) unless told to audit another branch, and
if the checkout you are reading from is on a different branch, say so and
confirm it holds the same commit. A local checkout on someone else's feature
branch is not the base branch.

*The base branch is the project's `base_ref`: `python devtools/book.py config base_ref` prints it (`book init` set it from the base-branch answer). `<base_ref>` below is what it prints; the base branch is that name without `origin/`.*

---

## Scope

Given a module: its FSD section(s) from Part 1, its plan, its feature folder,
its tests. Given the whole project: every row in Part 1 whose status is Built,
one module at a time, same method. **State the boundary at the top of the audit report** (the matrix header before 1.6)
— which sections are in, which adjacent ones were left out and why.

**Read only what the scope names.** The module's sections of the FSD, its plan,
its feature folders and the tests whose names cite it — not the whole FSD, not
sibling modules. Reach outside only to follow a call the trace leads to, or a
global section (below). An existing row — in the register, or the matrix
before 1.6 — whose code and test still exist at the audited commit is
re-checked at those lines, not re-derived.

**Three or more modules:** audit each in its own read-only agent, in parallel —
each gets this skill, its module's scope and the audited commit, writes
nothing, and returns its rows and findings in the
[templates'](references/audit-templates.md) shape. This session audits the
global sections itself, then is the **only writer** to the register (or the matrix) and `docs/Audit/`: it
merges the rows, keeps IDs stable, and resolves any two agents that disagree
about a shared mechanism. One or two modules: audit them here.

**Global sections (the FSD's rules for every screen — paging, search, auditing) bind every module** —
a module can satisfy its own section and miss a rule that applies to all of them. They are
audited **once, in their own block**, against the shared mechanism that
implements them — a shared base handler, a search helper, an interceptor, an
architecture test — and a proof of the shared mechanism
counts for every module that goes through it. A module's block then cites
the global ID, and adds a row of its own only where the module **bypasses or
deviates from** the shared mechanism (a hand-written handler that trims its
own search, a list that opts out of paging).

**FE-only requirements** (navigation, toasts, frozen columns, blank-state
headings) are `NOT_APPLICABLE` **with the reason stated** — and the backend's
half, if any (the data the screen needs), still gets its own row.

## Before build: the tests a module owes

`/book:fact-check before-build <module>` runs on a **planned, not yet built** module, so its tests are
written before its code (`.claude/book/tests.md`: each acceptance criterion has a test tagged with it, and
the error cases the requirement names are criteria too). It is the same matrix, started early — one list of
requirements, not a second one in the plan.

1. **Pass 1 only (FSD → Plan)**, on the module's sections, with the extraction and IDs below. Passes 2 and 3
   have no code to read yet.
2. **One row per requirement**, `NOT_BUILT` in the register (`MISSING`, `Code evidence` `—`, in the old
   matrix), and in *Tests* (*Test evidence*) the test it owes, prefixed `planned:` — a name in the project's test style that states the behaviour, and the
   cases: the success path; each validation and its FSD message word for word; each limit and default; the
   role allowed and the one refused (authorization §2, or the FSD's permission sections where the project has no such plan); a second tenant, account or user that must not see
   or change it, where the data is scoped; a fixed query count for a list. One test may cover several
   rows; a row the backend cannot test is `NOT_BACKEND` (`NOT_APPLICABLE`) with its reason.
3. **Nobody reads them as gaps.** In the register `NOT_BUILT` already says so. In the old matrix the
   block header says `before build`, the FSD revision and the plan's date.
4. **The plan's Tasks cite the ids** — each task of our role (`[book] our_role`, default `BE`) names the requirement ids it delivers — so
   `/book:self-review` and the after-build audit check the same list. The plan does not copy the rows.
5. **Where:** on the feature's own branch, with its plan (docs/CLAUDE.md, *Which branch a doc change goes
   on*). A requirement pass 1 finds the plan missing or reinterpreting is a finding, as always; a gap in
   the FSD is a question for `open-questions.md`.

After the build, the normal audit re-checks these rows: a `planned:` test that now exists and passes makes
the row `VERIFIED`, with the test's real name in *Tests*; one never written leaves it `BUILT` (`PARTIAL`
with `Test: none`).

---

## Requirement extraction and IDs

One row per **atomic, checkable statement** in the FSD: a field, a validation,
a default, a message, a state transition, an authorization rule, a list
column, a sort, a filter. Not one row per paragraph.

**ID scheme:** `<id_prefix>-<section>-R<nn>` (`python devtools/book.py config requirements.id_prefix`
prints the prefix) — `FSD-2.13.6-R08`. Stable for life: never renumber, never reuse; a requirement that
vanishes from the FSD keeps its row and id, the Note naming the revision that removed it; the register has
no status for *removed*, so ask the person which one the project uses, never pick one. The IDs are held in
the register (`docs/requirements/`; the matrix in `docs/Audit/` before 1.6) and cited by plan Tasks;
code is cited by `path:line`, tests by class and method name. The FSD is never edited to carry them.

---

## The three passes

Run all three. Each finds what the others cannot.

**1 · FSD → Plan.** For every requirement: is it in the plan, where, and does
the plan's wording *change* it? Flag missing, partial, contradicted, and
interpretations that alter behaviour ("we read X as Y"). A plan task marked `Moved` or `Dropped`, or a §2 decision, with a real landing place is a decision, not a gap; one whose
landing place does not exist is a finding.

**2 · Plan → Code.** For every plan item: the handler, entity, validator,
endpoint, migration or repository that implements it, and the test that
proves it. Flag planned-not-built, partial, differs-from-plan, and "plan says
shipped, no evidence".

**3 · Code → FSD.** Read the feature's code cold and ask *what does this
actually do?* — validators, error messages, state guards, query filters,
permissions, defaults. Every behaviour either traces to an FSD requirement, an
answered question, or a plan decision — or it is **`UNTRACED`**. Useful is not
the same as specified.

**Evidence order when sources disagree** is `book:check-docs`'s Phase 4: FSD,
then dated answers in `open-questions.md`, then the plan's design, then integration and
architecture tests, then code, then schema, then unit tests, then comments.
Say which two disagreed; never quietly pick.

---

## Status vocabulary

**The register's statuses**, with the old matrix's beside them (a Book before 1.6; its own vocabulary and what each needs are in [`references/audit-templates.md`](references/audit-templates.md)):

| The audit found | Register | Old matrix |
|---|---|---|
| In code, and a test proves it | `VERIFIED` — *Tests* names the test, *Verified at* the commit and date | `VERIFIED` |
| In code, all or part, with no proving test | `BUILT` — the Note says what is missing | `PARTIAL` |
| Not built, no deferral | `NOT_BUILT` | `MISSING` |
| Code does something different | `CONTRADICTED` — the Note names its defect. Not raised yet: leave the row as it was (`check-book.py` rejects `CONTRADICTED` without a D id), list it as a candidate in `spec-audit-findings.md`, and write the row once raised | `CONTRADICTED` |
| Behaviour no requirement asks for | a row in *Untraced behaviour*, `UNTRACED` (`ACCEPTED` with the decision) | `UNTRACED` |
| Not this repository's | `NOT_BACKEND` — the reason in the Note | `NOT_APPLICABLE` |
| Deferred by a decision | `DEFERRED` — the release or reason in the Note | a plan task marked `Moved` or `Dropped`, or a §2 decision |
| The FSD changed since *Verified at* | `REVERIFY`, until re-checked | — |
| Could not be determined | the status stays as it was; the Note says *not verified at `<commit>`: `<why>`*, and the report lists it | `UNVERIFIED` |

**Code existing is not `VERIFIED`.** An endpoint, a DTO field or a validator
rule with no test naming the behaviour is `BUILT` (the matrix's `PARTIAL`), with no test named.

**`VERIFIED` and `CONTRADICTED` say how they were established:** `(observed)`
when a test or a run showed the behaviour, `(traced)` when it was derived by
reading the code path. A traced contradiction is a real finding, and the
first action on it is a test that observes it.

---

## Outputs — the register and `docs/Audit/`, and only there

Templates in [`references/audit-templates.md`](references/audit-templates.md):

- **The rows:** the register, `docs/requirements/<module>.md` (a 1.6 Book), or `spec-traceability.md`, the
  matrix, one row per ID (before 1.6).
- **`spec-compliance-audit.md`** — the report: date, FSD version, plan dates,
  commit audited, scope, then findings by pass. **No score, rating or
  percentage** — a number hides the row that failed.
- **`spec-audit-findings.md`** — one entry per actionable finding, `SA-<nnn>`,
  with its own lifecycle (`Open` → `Resolved <date>` / `Superseded`).

**Updating an existing audit:** keep the IDs, keep history, flip statuses
with a date, mark resolved findings resolved. In the register a row says what is true now — its status,
*Verified at* and Note — and the change that moved it is in the commit, not the row (the register's
rules). Nothing obsolete stays presented
as current; nothing current is deleted to make room.

**Boundaries.** A defect already in `docs/defects.md` is cited as `D<nn>`,
not re-described. A compliance gap that is *not yet* a defect is a **candidate**
here: this skill never writes `defects.md`. The report lists the candidates and
stops; the ones the person approves go to `/book:raise` as **one batch**, and their
register Notes then name the D ids. A QA case is `qa-artifact-test-suite.md`'s, an FE endpoint
is `fe-api-coverage.md`'s, an ambiguity in the FSD is a **question for
`open-questions.md`** — the finding names it and stops; it does not invent
the answer.

---

## Final gate

Close every audit with, explicitly: FSD → Plan (all represented? any
reinterpreted?), Plan → Code (all built? what is missing?), Code → FSD
(conforming? what is untraced?), Tests (which requirements have no meaningful
test evidence?), and the counts per status. **Never write "fully compliant"
while any material row is `NOT_BUILT`, `BUILT`, `CONTRADICTED`, `UNTRACED`, `REVERIFY` or not
verified** — in the old matrix, `MISSING`, `PARTIAL`, `CONTRADICTED`, `UNTRACED` or `UNVERIFIED`. Then `python devtools/checks/check-book.py`, which fails a register row out of shape.

---

## Red flags — stop and re-read the rule

| The thought | What it actually is |
|---|---|
| "Built, just untested" | `BUILT` (the matrix's `PARTIAL`). Untested is unverified |
| "Harmless in practice" | The FSD said something else. `CONTRADICTED` |
| "That reading is defensible" | A reinterpretation. Flag it; the BA decides |
| "Benign, documented in the plan" | Documented where, against which FSD line? If nowhere: `UNTRACED` |
| "The plan's reading of the FSD numbering" | The plan is under audit. Cite the PDF page and heading |
| "A related feature covers it" | Which requirement, which line, which test? |
| "FE-only" with no reason | `NOT_BACKEND` (`NOT_APPLICABLE`) carries its reason in the Note, or it is not verified |
| "Close enough" | `CONTRADICTED` beats close enough. `NOT_BUILT` (`MISSING`) beats implied |
| "I'll audit the checkout I'm on" | Name the commit of the base branch |

---

## What next

- **`MISSING`, `NOT_BUILT` or `CONTRADICTED` in a completed module:** the approved candidates to
  `/book:raise` as one batch, the day they are confirmed (the Book's rules, *Defects*).
- **A requirement the FSD leaves open:** a question in `docs/open-questions.md` with a recommendation,
  never a guess in the plan.
- **`UNVERIFIED`:** name what could not be checked, and run the audit again once it can be.
- **The register or the matrix changed:** it lands through a pull request, like any other doc.
- **After `before-build`:** write each task's `planned:` tests first, then the code; `/book:impact` for
  what the module reaches.
- **In a flow** (`/book:flow`): `new-feature` → `/book:impact`; `finish-feature` → `/book:check-guides`; `spec-says-x` → `/book:raise`; `qa-build` → `/book:check-permissions`.
