# fix-defect

**C1 · Defects and questions.** **Trigger:** a bug is confirmed.
**Packs:** none.

## Steps

1. `/book:raise defect` — the row the same day, its Type and Source, the FSD section it breaks.
2. ✋ Check the fix against the FSD; if they disagree, stop and ask the module's owner.
3. Fix it, with a test that fails first.
4. `/book:raise close` — re-verified, the row moved to the archive, *Fixed in* the branch; before the review, so the review covers it.
5. ⏸ `/book:self-review` — in a fresh session or a subagent; until READY.
6. `/book:commit` — the D id in the message.
7. ✋ `/book:ship`.
8. After the merge: `after-merge` (`/book:progress` puts the PR in the row's *Fixed in*; the next `/book:release-notes` lists it as fixed).

## Loops

- ⟲ step 5 until READY, at most 3 rounds.

## Done when

Merged, and the defect row is closed.
