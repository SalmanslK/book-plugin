# What to compare between code and documentation

**Shared by `book:check-docs` and `book:update-docs`.** Both skills walk the same
ground; they differ in what they do on arrival. `book:check-docs` reports a
mismatch without presuming which side is wrong. `book:update-docs` rewrites the
documentation to match, and stops where it cannot be sure the code is right.

Keeping one list means adding a concern here reaches both. Two copies drift, and
the one nobody updated silently stops checking.

**The .NET names below are the dotnet pack's** (`ISender`, `appsettings`, `[Fact]`, `UnitTests`,
`dotnet test`, a `.Designer.cs`): on another stack, read each as that stack's equivalent, and skip what
it has no equivalent for.

**Prefer tracing one real path end to end over skimming ten.** A single flow
followed from endpoint to database finds more than a survey of every file.

---

## Architecture

Project references and dependency direction. The folder tree and class-placement
tables in `docs/architecture.md` §1–§2 — where a class *actually* lives against
where the guide says it goes. The request pipeline and its behaviours, the
interceptors, and the order they run in.

**These drift silently because nothing fails when they do.** No build breaks
because a document describes a folder that was renamed.

## Domain

Aggregates, value objects, invariants, enums and their values, domain events.

Check the vocabulary in `docs/system-overview.md` against real type names. **A
renamed concept surviving in the glossary is how two people end up meaning
different things** — and neither notices, because each is internally consistent.

## Database

Tables, columns, nullability, keys, **indexes and their filters**, unique
constraints and what they are scoped by, migrations against the model snapshot,
and whether `database-scripts/seed/` still matches the schema.

**Index filters are the ones that matter**, where the project soft-deletes or has a scope. A unique index that forgets
the soft-delete filter (`deleted_at IS NULL`) or the scope column (`tenant_id`) is a live bug, not a documentation defect —
escalate it rather than writing it down.

## API

Route, method, request and response shapes, status codes, the permission each
endpoint requires, paging, filtering, sorting, error contracts. Compare against
the API surface tables in the feature plans. **FE guides are `/book:check-guides`'s** (with
`guides_check.py`): run it for a guide rather than comparing it by hand here.

## Flows

Trace the real path:

```
endpoint → ISender → behaviours → handler → domain → repository
        → SaveChangesAsync → interceptors → domain events
```

**Follow the path the code takes, not the one the architecture implies.** The gap
between those two is where the interesting findings are.

## Cross-cutting behaviour

Soft delete, tenancy and tenant scoping, auditing, authorization, validation, rate
limiting, health probes.

Each is enforced centrally, so **a gap is invisible until it matters**. Check that
the central mechanism is applied to everything it claims to cover, not that it
exists.

## Status and state

Enums, allowed transitions, terminal states, and the rules guarding them.

## Configuration and deployment

`appsettings` keys against the options classes and their validators. The runbook
against the Compose files and the Dockerfile. Environment names — matched exactly,
and case-sensitive on Linux.

## Tests

`UnitTests` for domain rules, `ArchitectureTests` for the guardrails,
`IntegrationTests` for anything touching a database.

**Read the test names** where they are sentences — they state intended
behaviour more plainly than most comments, which makes them unusually good
evidence of intent.

## Diagrams

Every diagram in `docs/`. Verify the components exist, the relationships hold, the
order is right, the names match, and every Mermaid block parses.

**A deliberately simplified conceptual diagram is not a defect.** Say so rather
than replacing it with implementation detail.

---

## Numbers

**Measure them. Do not carry them forward.**

Test counts, feature counts, question counts and branch state are the
most-quoted and least-checked facts in any repository, and easily wrong — even by
arithmetic that looks reasonable. Run the suite and
read the total. Count the rows. Check `git log`.

**Where a tool prints the real number, take it from the tool, not a grep:**

| A doc states | The real number |
|---|---|
| Tests defined (`[Fact]`/`[Theory]` methods) | `python devtools/checks/test-trend.py` — its `From … tests … to N on <date>` line gives the count on `<base_ref>` (`git fetch` first) |
| Routes and endpoint groups | `python devtools/checks/gen-api-contracts.py --check`; when it says up to date, the **N routes across M endpoint groups** line of `docs/api/api-contracts.md` is current |
| Modules | the Grep tool's count of `^\[\[modules\]\]` in `devtools/factory/factory.toml` — the modules `book impact` maps |

No tool prints a run's **executed, passed or skipped** counts without running it — theories
expand and the integration tests may skip — so a doc quoting a run is checked against a run
(`dotnet test`, or `ci-local.sh`'s summary), as above. Question, defect and feature counts are
counted from their rows.

**A count you did not verify this pass is a count you must not write.** When the suite
cannot run — no database for them (the dotnet pack: Docker, or `[deploy] test_db_variable`), so the integration tests skip — the finding
is `could not check`, never the last known number.

---

## Where drift does the most harm

Not a list to pad a report with. These are the places a project is hurt most when docs and code part.

- **Tenancy and tenant scoping** (only where `[book] scoping_word` names a scope; else skip). Every aggregate tenant-scoped, the architecture
  test's allow-list, unique indexes leading with `tenant_id`, the query filters,
  and the scoping marker on anything that belongs to one tenant
  (the architecture guide's tenancy section, where it has one). **A gap here is a
  cross-customer or cross-tenant data leak** — treat any finding as Critical until proven otherwise.
- **Soft delete versus inactive.** Two different things that look identical in the
  database; conflating them causes rework.
- **Authorization.** The `Permissions` catalogue and the seeded roles against
  `docs/plans/authorization.md` §2 (the project's plan),
  which is drawn from the FSD (and the permissions matrix, if the project has one: see
  `requirements/read-me.txt`) — and the
  default-deny behaviour of a permission no role holds.
- **Migrations against the model snapshot.**
- **Feature plans versus what shipped**, especially anything still marked
  `[PROPOSED]` that has since been built or dropped.
- **Question numbering and counts** in `docs/open-questions.md` — every question in
  exactly one section, statuses matching placement, totals adding up.
- **The deployment runbook** against the actual Compose files and Dockerfile.
