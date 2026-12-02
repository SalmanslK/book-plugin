# new-feature

**B1 · Features.** **Trigger:** start a feature: from an FSD section to an approved plan.
**Packs:** none.

## Steps

1. `/book:check-sources` — is the section current?
2. `/book:plan` — the template, the FSD sections, the feature-index row, the Tasks.
3. `/book:outline-api` — the plan's API section, from the wireframes and the FSD.
4. `/book:fact-check before-build` — each requirement's id and the test that must prove it; the plan's tasks cite the ids.
5. `/book:impact` — what it reaches.
6. `/book:raise question` — for each gap.
7. ✋ The person approves the plan; the session ends.

## Loops

- ⟲ steps 2–6 while questions come back answered, at most 3 rounds.

## Done when

The plan is approved with no unraised gap; next, `build-task` for each task.
