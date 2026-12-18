---
name: check-permissions
description: >
  Use to check who may do what: FSD role rules changed, a module added, before a QA build. Sets the
  FSD's role rules against authorization §2 and the code; reports gaps. Writes nothing.
argument-hint: "[module | branch | all]"
allowed-tools: Read, Grep, Glob
---

# /book:check-permissions [module | branch | all] — who may do what, three ways

**Who may do what** lives in three places, and they drift apart:

1. **The FSD** — the role rules: which role may list, view, create, edit, delete, change status, approve.
   **It wins every conflict** (`docs/open-questions.md`, *Which document wins*).
2. **`docs/plans/authorization.md` §2**, where the project keeps one (none: say so and compare the FSD with the code alone) — the permission catalogue drawn from it, the *Not
   permission-gated* list, the *Rules that are not permissions*, and §4's recorded gaps.
3. **The code** — the catalogue (`Permissions.cs` in the dotnet pack), the permission each request
   declares, what each route therefore needs (`docs/api/api-contracts.md`, generated), the seeded roles,
   and the handlers that enforce target rules.

**This skill never makes a permissions matrix** (`requirements/read-me.txt`; [Reading the FSD](../fact-check/references/reading-the-fsd.md)): the FSD stays the owner of
who may do what, with the client's permissions matrix where the project has one (see
`requirements/read-me.txt`; read its Sheet as CSV, never its PDF). The role × action view you build is part of the
report, never a file. **You write nothing**: each gap becomes a defect, a question or a §2 fix only
when the person approves it.

Check how this project creates and seeds its roles, and say so (many seed only an administrator and
create the rest at run time). So "role X may delete" is checked as **"a permission exists for delete, gates the delete
route, and the FSD's roles can be given it"** — not as a seeded grant.

*The Book's command is `book`: `python devtools/book.py <command>` from the project's root.*
*No Book here?* A repository without `devtools/book.py` has no Book: say this skill works only in a repository with a Book (`/book:setup` installs one, if the person wants it), and do nothing else.
*The base branch is the project's `base_ref`: `python devtools/book.py config base_ref` prints it (`book init` set it from the base-branch answer). `<base_ref>` below is what it prints; the base branch is that name without `origin/`.*
*An older Book?* A Book before 1.7.0 has no `devtools/skills/`, where the scripts this skill runs live: say `/book:upgrade` brings them, and stop.

## Scope — decide it first

| Asked about | Scope |
|---|---|
| A module | Its FSD section, its §2 row, its routes |
| A branch or "this change" | `git diff --name-only <base_ref>...HEAD` plus `git status`: the modules whose requests, endpoints or catalogue changed |
| `all`, or before a QA build | Every module the FSD gates |

Say the scope in the report's first line.

## 1. The mechanical half — run the script

```
python devtools/skills/permission_map.py
```

It reads §2, the code's catalogue and the contracts, and prints: the catalogue differences (§2 against
the code), permissions declared by no route and routes declaring an unknown one, the module → action →
routes map, and the routes **no permission gates** (any signed-in user) and the anonymous ones. Its
counts are checked against the contracts' own count line; a **MISMATCH** means read the contracts by
hand. **BLOCKED** (no plan, no catalogue, or a §2 it reads no permission from) stops the script there: say
what is missing. With no plan, compare the FSD with the code by hand and report it as hand-checked. It reads §2 in either shape: one module per row, or one permission per row with role
columns. It finds the catalogue through the contracts, so a stack without generated contracts is
**BLOCKED** unless it is told where things are: `--catalogue <the permissions file>` (and `--plan`,
`--contracts` where they live elsewhere). With `--catalogue` and no contracts it makes the catalogue
comparison only; say the route checks were not made. It parses **C# constants only**: on another stack a code
count of 0 means *not parsed*, not *missing* — compare the catalogue by hand and report it as hand-checked.

Cite its lines; do not re-derive them by reading.

## 2. The judgement half — the FSD

For each module in scope, locate its permission and role sections with
`book fsd-page "<heading>" --print` ([reading the FSD](../fact-check/references/reading-the-fsd.md)) and
read them — a section a delta since `V<n>` names reads from the newest `text.txt` among those deltas instead (same reference).
Note every action the FSD names and **which roles may do it**, with the section number and
heading. Where the FSD is silent, read the client's permissions matrix (CSV) where the project has one: it
is the source then. Only where both are silent is an action the code gates a question, not a finding against
the code.

Then check, and record each failure as a finding. Where a check names a part of the authorization plan the
project does not record (a list, §3 or §4), say it was not checked:

| # | Check | Severity when it fails |
|---|---|---|
| P1 | Every action the FSD restricts has a catalogue permission and **gates its route** | **Critical** if the route is open to every signed-in user; High if the permission is missing |
| P2 | Every route open to any signed-in user (section 4) is one the FSD lets every user do, and is on §2's *Not permission-gated* list — own account, own session, reference lists, name-and-id dropdowns | **Critical** when it returns or changes someone else's data |
| P3 | Every anonymous route (section 5) is one the FSD opens to the public (sign-in, reset, health, docs) | Critical |
| P4 | **Granularity:** where the FSD lets one role do an action and not another, the two sides are separate permissions. One permission covering both cannot express the rule | High |
| P5 | Every permission traces to an FSD action. One neither the FSD nor the matrix gives is invented ([`/book:outline-api`](../outline-api/SKILL.md) forbids it) | Medium |
| P6 | Every rule that depends on the **target** ("may not edit an administrator", "only their own business unit") is in §2's *Rules that are not permissions*, and its error code is enforced in a handler (search the code with the Grep tool) | High |
| P7 | §2 matches the code's catalogue (script section 1), and every catalogue permission gates a route (section 2) | Low (doc drift) / Medium (dead permission) |
| P8 | Every contradiction already known is in §4 with a question in `open-questions.md` | Low |
| P9 | Every permission in scope has a holder and a non-holder test (authorization §3, step 4): search the tests for it with the Grep tool. Where the project has an open allow-list and a test over it, every entry has a reason | Medium |
| P10 | A role the project seeds beyond the Administrator, or a default role the FSD names, holds exactly what the FSD grants it | High |

**Never settle a P-finding by assuming.** If the FSD and the code disagree and the FSD is ambiguous, it
is a question for the BA. Report it so; do not pick a side.

## The report

```
Scope: <module | branch | all> — FSD V<n> [+ delta <stamp>], plan §2, code at <commit>
Script: <counts line>; <BLOCKED / MISMATCH / clean>

| Role ↓ / Action → | list | view | create | edit | delete | setstatus | … |   ← per module, from the FSD
| <role>            | ✓ §4.2 | … |

| # | Check | Severity | FSD (section, heading) | §2 | Code (file:line or route) | What to do |
```

What to do is one of: **defect** (the code is wrong against a clear FSD rule), **question** (the FSD is
silent or contradicts itself), **§2 fix** (the plan is wrong against the code and the FSD), or **test**
(the rule holds but nothing proves it). End with the counts by severity and "nothing written".

## What next

- **The defects and questions the person approves:** to `/book:raise` as **one batch** (one approval, one
  id allocation); a contradiction also gets its §4 row.
- **A §2 fix:** on a docs branch (docs/CLAUDE.md, *Which branch a doc change goes on*);
  the code changes only through a defect.
- **Missing tests:** with the module's next change, or as a task in its plan.
- **In a flow** (`/book:flow`): `docs-health` → `/book:trim`; `qa-build` → `/book:check-docs`.
