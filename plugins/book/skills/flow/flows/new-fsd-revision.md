# new-fsd-revision

**A2 · Requirements.** **Trigger:** a new FSD version landed.
**Packs:** fe-guides.

## Steps

1. `/book:check-sources fsd` — records the change (a delta between captures, the new `V<n>` on the capture day) and names the sections that moved.
2. `/book:impact` — on each changed section.
3. ✋ `/book:sync-sources` — reuses step 1's run and checks the other sources; plans, FE guides, QA suite, overview, Part 3, then fact-check on the modules the change reaches; the person approves the plan changes.
4. `/book:check-guides` — the FE guides against the change.
5. ✋ `/book:publish-guides` — if a guide changed.
6. `/book:progress`.

## Loops

- ⟲ step 4, and sync-sources' fact-check on the modules a fix touched, until no new gap, at most 3 rounds; each gap becomes `/book:raise` (defect or question).

## Done when

Every changed section is in its plan, guide and tests, or raised.
