---
name: impact
description: >
  In a Book repository, use when asked what a change reaches — "what does this branch touch", "what does this
  FSD change land on". Lists the modules, requirement ids, tests to run, FE guides, plans and generated docs
  to update, and the local-CI tier. Changes no code. Not for a review (book:self-review) or an audit
  (book:fact-check).
allowed-tools: Read, Grep, Glob
---

# Impact analyzer

Answers one question: **what does this change reach?** The deterministic part is
`book impact`; this skill adds what a path map cannot see. It changes no code.

*The Book's command is `book`: `python devtools/book.py <command>` from the project's root.*
*No Book here?* A repository without `devtools/book.py` has no Book: say this skill works only in a repository with a Book (`/book:setup` installs one, if the person wants it), and do nothing else.

*The base branch is the project's `base_ref`: `python devtools/book.py config base_ref` prints it (`book init` set it from the base-branch answer). `<base_ref>` below is what it prints; the base branch is that name without `origin/`.*

## Input — one of

- **The current branch** (default): everything that differs from `<base_ref>`,
  committed or not.
- **Paths** the change will touch, before any code exists.
- **An FSD section** (for an FSD revision or a curveball): `python devtools/book.py impact
  --block "<section number or heading>"` prints only that section's rows of the requirements record (written
  by `/book:fact-check`; never read the whole record): the register, `docs/requirements/`, in a Book from
  1.6, else `docs/Audit/spec-traceability.md` (a Book without the register: `/book:upgrade`). "No block names" is no answer: search with the Grep tool, case-insensitive, for `<section name>` in `docs/requirements/`. Take the code paths and tests its rows and plan tasks lead to, and analyse those.
  A section with no rows is unbuilt — say so, and name the plan that would own it from `docs/project.md`.

## Steps

**If `book impact` fails at any step**, say so and stop — a map that did not run is not an empty one.

1. **Run the map.** `python devtools/book.py impact [paths…]`. It gives
   the modules (from `factory.toml`), each module's integration-test filter, FE guide
   and plan, the cross-cutting paths no module owns, the requirement ids the
   requirements record ties to the changed files, and the generated docs to regenerate. In a 1.6 Book
   that prints none, the ids are the module's rows in `docs/requirements/<module>.md`.
2. **Add what the map cannot see** — each only if the change reaches it:
   - **Callers in other modules.** A delete guard, a lookup, a shared handler another
     module calls into: a grep for the type name in the application code (the dotnet pack's `src/`). Each caller's module joins the list — its tests run too
     (`tests/CLAUDE.md`).
   - **The FE contract.** An endpoint, request or response DTO, permission or error
     message changed (the fe-guides pack): the module's guide, `api-conventions.md`
     if the rule is global, and `fe-api-coverage.md` (each where it exists); in the dotnet pack also the Postman
     journey (`src/<Name>.API/CLAUDE.md`).
   - **Permissions.** The permission catalogue, the role model or a command's permission (in the dotnet pack:
     `Permissions`, the `Role` aggregate):
     `plans/authorization.md` (the project's plan, where it keeps one) and whatever endpoint returns the signed-in user's
     permissions.
   - **Schema.** A migration: the ERD, the idempotent-script proof
     (`src/<Name>.Persistence/CLAUDE.md` (the dotnet pack)),
     and any seed script (the dotnet pack: `database-scripts/seed/`).
   - **QA.** The requirement ids' rows in
     `docs/qa-artifact-test-suite.md`.
   - **Open items.** Open `D`/`Q` rows in `docs/defects.md` and
     `docs/open-questions.md` naming the same module or ids.
3. **Take the tier from the tool**: `python devtools/book.py impact --ci [paths…]`
   prints `tier=` — `full`, `modules`, `build` or `checks`, what `ci-local.sh` runs
   (local CI tiers) — and `reason=`, the path or
   module that set it. Report both as printed; never work a tier out by hand.

## Output — this shape, always

```
Impact — <branch or paths or FSD section>
Local-CI tier: <full|modules|build|checks> — <the reason book impact --ci printed>

Modules: <name> (tests: <filter>) …
Cross-cutting: <paths>, so the whole integration suite runs | none
Requirement ids: <FSD-…-R…> …
Callers outside these modules: <module — type — why> | none found

Run:    <the [commands] integration command with each module's filter, or ci-local.sh at the tier>
Update: <each doc or guide, and why>
Regenerate: <generated docs>
Open items touching it: <D/Q ids> | none
Unknown: <what could not be determined, and how to find out>
```

Say **"none"** rather than leaving a line out — an absent line reads as not checked.

## What next

- Before a PR: `/book:self-review`, then `sh devtools/checks/ci-local.sh` at the tier above.
- An FSD section with no rows: the plan that would own it, or a new plan from the template.
- Requirement ids in doubt: `/book:fact-check` on the module.
- **In a flow** (`/book:flow`): `new-fsd-revision` → `/book:sync-sources`; `answers-arrived` → `/book:sync-sources`; `new-feature` → `/book:raise`.
