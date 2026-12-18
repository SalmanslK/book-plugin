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

You are auditing whether **the FSD, the plan and the code say the same thing**, and whether that can be *shown*,
requirement by requirement, with a file and a line on every claim. This is a **compliance and traceability audit**,
not a code review: quality, performance, style and security are someone else's skill unless they change what the
FSD asked for.

**The FSD is immutable here. It wins every conflict, and this skill never edits it.** Everything this skill writes
goes under **`docs/Audit/`** and the requirements register **`docs/requirements/`**, nowhere else (the one
exception: `before-build` adds requirement ids to the plan's Tasks, step 4).

*The Book's command is `book`: `python devtools/book.py <command>` from the project's root.*
*No Book here?* A repository without `devtools/book.py` has no Book: say this skill works only in a repository with a Book (`/book:setup` installs one, if the person wants it), and do nothing else.
*The base branch is the project's `base_ref`: `python devtools/book.py config base_ref` prints it (`book init` set it from the base-branch answer). `<base_ref>` below is what it prints; the base branch is that name without `origin/`.*

## Which record: the register or the old matrix

| The Book | The requirement rows go in | Report and findings |
|---|---|---|
| **From 1.6** — `docs/requirements/` exists | **The requirements register**: `docs/requirements/<module>.md`, one per module, the table `\| Id \| FSD \| Requirement \| Plan task \| Tests \| Status \| Verified at \| Note \|` and an *Untraced behaviour* table `\| Id \| Code \| What it does \| Status \| Note \|`; long evidence in `docs/requirements/evidence/<module>.md`. Rules: `.claude/book/docs.md`, *Requirements register* | `docs/Audit/spec-compliance-audit.md`, `docs/Audit/spec-audit-findings.md` |
| **Before 1.6** — no register | The matrix, `docs/Audit/spec-traceability.md` ([templates](references/audit-templates.md)); `/book:upgrade` moves it to the register | the same two files |

In a 1.6 Book `docs/Audit/spec-traceability.md` is a retired one-line stub: **never write rows to it**. One whose
matrix still holds rows and has no register is converted first (`/book:upgrade`, `book requirements import`): say so
and stop. New register ids take `[requirements] id_prefix` (`book config requirements.id_prefix`); an id already
there, a converted `PLN-…` one too, is kept. *FSD* is the section and versions (`§2.7.1 · V11–V15`); *Verified at* is
`<commit> <date>`; `check-book.py` holds the shape and statuses.

**Evidence or UNVERIFIED.** Never "implemented", "covered" or "compliant" from a related feature existing, a plan
saying so, or a comment claiming it.

**An unreadable FSD section means no audit of that module.** If a module's section cannot be read (no PDF, an
extraction refused or garbled past citing), write no rows for it, finish the modules that could be read, and open the
report with which module was not audited and why. No PDF at all: stop before writing anything and tell the person.
One unreadable requirement in an otherwise readable section is `UNVERIFIED` with the reason.

---

## Inputs, and where they are

| | Where | Read it how |
|---|---|---|
| **FSD** | `requirements/fsd/… - V<n>.pdf`, **highest `n` numerically**, plus any delta since it (`requirements/fsd/deltas/`) | `book fsd-page "<heading>"` locates the section's pages ([`references/reading-the-fsd.md`](references/reading-the-fsd.md)); print only those. A section a delta names reads from the newest `text.txt` among them and is cited `V<n> + delta <stamp>`. Quote section numbers **and** heading text |
| **Plan(s)** | `docs/plans/<feature>.md`, found through `docs/project.md` Part 1 | §1 *What the FSD says*, §2 decisions, §8 open questions, the *Why* lines, and Tasks marked `Moved` or `Dropped` are load-bearing; build history is `docs/archive/plans-history.md` |
| **Answered questions** | `docs/open-questions.md`: a dated BA answer outranks any plan text written before it | *Resolved* holds the rule in force; the full record is `docs/archive/questions-resolved.md`; Part 3 of `project.md` and `docs/archive/requirements-history.md` say what moved between revisions |
| **Code** | Where the stack's `CLAUDE.md` says (dotnet pack: `Domain/Features/`, `Application/Features/<Feature>/`, `API/Endpoints/`, `Persistence/`) | Trace entry point → handler → domain → storage |
| **Tests** | The folders `tests/CLAUDE.md` names | A test is evidence only if it exercises the behaviour the requirement names |
| **Existing record** | The register (or matrix) and `docs/Audit/`'s report and findings | Update, never recreate |
| **Adjacent owners** | `docs/defects.md`, `docs/qa-artifact-test-suite.md`, `docs/api/fe-api-coverage.md`, `docs/open-questions.md` | **Reference by id; never restate or re-log** |

**Where the writes go.** A standalone audit is a general refresh (docs/CLAUDE.md, *Which branch a doc change goes
on*); check the branch before the first write.

**Audit a commit, not a working tree.** Record it as `<base_ref>@<sha>` (`git rev-parse --short <base_ref>`) unless
told to audit another branch; if the checkout is on a different branch, say so and confirm it holds the same commit.

---

## Scope

Given a module: its FSD section(s) from Part 1, its plan, feature folder and tests. Given the whole project: every
Part 1 row whose status is Built, one module at a time, same method. **State the boundary at the top of the audit
report**: which sections are in, which adjacent ones were left out and why.

**Read only what the scope names**: the module's FSD sections, plan, feature folders and the tests whose names cite
it, not sibling modules. Reach outside only to follow a call the trace leads to, or a global section. An existing row
whose code and test still exist at the audited commit is re-checked at those lines, not re-derived.

**Three or more modules:** audit each in its own read-only agent, in parallel; each gets this skill, its module's
scope and the audited commit, writes nothing, and returns rows and findings in the
[templates'](references/audit-templates.md) shape. This session audits the global sections itself, then is the
**only writer** to the register and `docs/Audit/`: it merges rows, keeps ids stable and resolves any two agents that
disagree about a shared mechanism. One or two modules: audit them here.

**Global sections** (the FSD's rules for every screen: paging, search, auditing) bind every module. They are audited
**once, in their own block**, against the shared mechanism that implements them (a base handler, a search helper, an
interceptor, an architecture test), and a proof of that mechanism counts for every module that goes through it. A
module's block cites the global id and adds a row only where the module **bypasses or deviates from** the mechanism.

**FE-only requirements** (navigation, toasts, frozen columns, blank-state headings) are `NOT_APPLICABLE` **with the
reason stated**; the backend's half, if any, still gets its own row.

## Before build: the tests a module owes

`/book:fact-check before-build <module>` runs on a **planned, not yet built** module, so its tests are written before
its code (`.claude/book/tests.md`: each acceptance criterion has a test tagged with it, and the error cases the
requirement names are criteria too). It is the same matrix, started early: one list of requirements, not a second
one in the plan.

1. **Pass 1 only (FSD → Plan)**, on the module's sections, with the extraction and ids below.
2. **One row per requirement**, `NOT_BUILT` in the register (`MISSING`, `Code evidence` `—`, in the old matrix), and in
   *Tests* the test it owes, prefixed `planned:`: a name in the project's test style that states the behaviour, and the
   cases: the success path; each validation and its FSD message word for word; each limit and default; the role
   allowed and the one refused (authorization §2, or the FSD's permission sections); a second tenant, account or user
   that must not see or change it, where data is scoped; a fixed query count for a list. One test may cover several
   rows; a row the backend cannot test is `NOT_BACKEND` (`NOT_APPLICABLE`) with its reason.
3. **Nobody reads them as gaps.** In the register `NOT_BUILT` already says so; in the old matrix the block header
   says `before build`, the FSD revision and the plan's date.
4. **The plan's Tasks cite the ids**: each task of our role (`[book] our_role`, default `BE`) names the requirement
   ids it delivers, so `/book:self-review` and the after-build audit check the same list. The plan does not copy the rows.
5. **Where:** on the feature's own branch, with its plan. A requirement pass 1 finds the plan missing or
   reinterpreting is a finding; a gap in the FSD is a question for `open-questions.md`.

After the build the normal audit re-checks these rows: a `planned:` test that now exists and passes makes the row
`VERIFIED`, with the test's real name in *Tests*; one never written leaves it `BUILT` (`PARTIAL` with `Test: none`).

---

## Requirement extraction and ids

One row per **atomic, checkable statement**: a field, a validation, a default, a message, a state transition, an
authorization rule, a list column, a sort, a filter. Not one row per paragraph.

**Id scheme:** `<id_prefix>-<section>-R<nn>`, for example `FSD-2.13.6-R08`. Stable for life: never renumber, never
reuse. A requirement that vanishes from the FSD keeps its row and id, the Note naming the revision; the register has
no *removed* status, so ask the person which one the project uses. Plan Tasks cite the ids; code is cited by
`path:line`, tests by class and method. The FSD is never edited to carry them.

---

## The three passes

Run all three; each finds what the others cannot.

**1 · FSD → Plan.** For every requirement: is it in the plan, where, and does the plan's wording *change* it? Flag
missing, partial, contradicted, and interpretations that alter behaviour ("we read X as Y"). A task marked `Moved` or
`Dropped`, or a §2 decision, with a real landing place is a decision, not a gap; one without is a finding.

**2 · Plan → Code.** For every plan item: the handler, entity, validator, endpoint, migration or repository that
implements it, and the test that proves it. Flag planned-not-built, partial, differs-from-plan, and "plan says
shipped, no evidence".

**3 · Code → FSD.** Read the feature's code cold and ask *what does this actually do?* Every behaviour traces to an
FSD requirement, an answered question or a plan decision, or it is **`UNTRACED`**. Useful is not specified.

**When sources disagree**, the evidence order is `book:check-docs`' Phase 4: FSD, dated answers, the plan's design,
integration and architecture tests, code, schema, unit tests, comments. Say which two disagreed; never quietly pick.

---

## Status vocabulary

| The audit found | Register | Old matrix |
|---|---|---|
| In code, and a test proves it | `VERIFIED`: *Tests* names the test, *Verified at* the commit and date | `VERIFIED` |
| In code, all or part, no proving test | `BUILT`: the Note says what is missing | `PARTIAL` |
| Not built, no deferral | `NOT_BUILT` | `MISSING` |
| Code does something different | `CONTRADICTED`: the Note names its defect. Not raised yet: leave the row as it was (`check-book.py` rejects `CONTRADICTED` without a D id), list it as a candidate in `spec-audit-findings.md`, write the row once raised | `CONTRADICTED` |
| Behaviour no requirement asks for | a row in *Untraced behaviour*, `UNTRACED` (`ACCEPTED` with the decision) | `UNTRACED` |
| Not this repository's | `NOT_BACKEND`, reason in the Note | `NOT_APPLICABLE` |
| Deferred by a decision | `DEFERRED`: release or reason in the Note | a `Moved` or `Dropped` task, or a §2 decision |
| The FSD changed since *Verified at* | `REVERIFY`, until re-checked | — |
| Could not be determined | status stays; the Note says *not verified at `<commit>`: `<why>`*, and the report lists it | `UNVERIFIED` |

**Code existing is not `VERIFIED`.** An endpoint, DTO field or validator rule with no test naming the behaviour is
`BUILT`. **`VERIFIED` and `CONTRADICTED` say how they were established:** `(observed)` when a test or a run showed it,
`(traced)` when derived by reading the code path. A traced contradiction is a real finding, and the first action on
it is a test that observes it.

---

## Outputs: the register and `docs/Audit/`, and only there

Templates in [`references/audit-templates.md`](references/audit-templates.md):

- **The rows:** the register, one row per id (before 1.6, the matrix `spec-traceability.md`).
- **`spec-compliance-audit.md`**, the report: date, FSD version, plan dates, commit audited, scope, then the findings
  by pass. **No score, rating or percentage**: a number hides the row that failed.
- **`spec-audit-findings.md`**: one entry per actionable finding, `SA-<nnn>`, with its own lifecycle (`Open` →
  `Resolved <date>` / `Superseded`).

**Updating an existing audit:** keep ids and history, flip statuses with a date, mark resolved findings resolved. A
register row says what is true now (status, *Verified at*, Note); the change that moved it is in the commit. Nothing
obsolete stays presented as current; nothing current is deleted to make room.

**Boundaries.** A defect already in `docs/defects.md` is cited as `D<nn>`, not re-described. A gap that is *not yet*
a defect is a **candidate** here: this skill never writes `defects.md`. The report lists candidates and stops; the
approved ones go to `/book:raise` as **one batch**, and their register Notes then name the D ids. A QA case is
`qa-artifact-test-suite.md`'s, an FE endpoint is `fe-api-coverage.md`'s, an FSD ambiguity is a **question for
`open-questions.md`**: the finding names it and stops.

---

## Final gate

Close every audit with, explicitly: FSD → Plan (all represented? any reinterpreted?), Plan → Code (all built? what
is missing?), Code → FSD (conforming? what is untraced?), Tests (which requirements have no meaningful test
evidence?), and the counts per status. **Never write "fully compliant" while any material row is `NOT_BUILT`,
`BUILT`, `CONTRADICTED`, `UNTRACED`, `REVERIFY` or not verified.** Then `python devtools/checks/check-book.py`, which
fails a register row out of shape.

## Red flags: stop and re-read the rule

| The thought | What it actually is |
|---|---|
| "Built, just untested" | `BUILT`. Untested is unverified |
| "Harmless in practice" | The FSD said something else. `CONTRADICTED` |
| "That reading is defensible" | A reinterpretation. Flag it; the BA decides |
| "Benign, documented in the plan" | Documented where, against which FSD line? If nowhere: `UNTRACED` |
| "The plan's reading of the FSD numbering" | The plan is under audit. Cite the PDF page and heading |
| "A related feature covers it" | Which requirement, which line, which test? |
| "FE-only" with no reason | `NOT_BACKEND` carries its reason in the Note, or it is not verified |
| "Close enough" | `CONTRADICTED` beats close enough; `NOT_BUILT` beats implied |
| "I'll audit the checkout I'm on" | Name the commit of the base branch |

## What next

- **`NOT_BUILT` or `CONTRADICTED` in a completed module:** the approved candidates to `/book:raise` as one batch, the
  day they are confirmed (the Book's rules, *Defects*).
- **A requirement the FSD leaves open:** a question in `docs/open-questions.md` with a recommendation, never a guess
  in the plan.
- **`UNVERIFIED`:** name what could not be checked, and run the audit again once it can be.
- **The register changed:** it lands through a pull request, like any other doc.
- **After `before-build`:** write each task's `planned:` tests first, then the code; `/book:impact` for what the
  module reaches.
- **In a flow** (`/book:flow`): `new-feature` → `/book:impact`; `finish-feature` → `/book:check-guides`; `spec-says-x` → `/book:raise`; `qa-build` → `/book:check-permissions`.
