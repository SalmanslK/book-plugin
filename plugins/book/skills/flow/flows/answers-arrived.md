# answers-arrived

**A3 · Requirements.** **Trigger:** the BA or the client answered our questions, in FSD comments or the Product Q&A.
**Packs:** fe-guides.

## Steps

1. `/book:check-sources` — reads the threads and the Q&A, and proposes each answered question's State.
2. `/book:impact` — on the sections and plans the answers reach.
3. ✋ `/book:sync-sources` — reuses step 1's run and checks any source it did not; records each answer and carries it into the plans; the person approves the plan changes.
4. `/book:raise defect` — only for an answer that contradicts built code which sync-sources did not already raise; then `fix-defect`.
5. `/book:check-guides` — if a guide shows the question as open.
6. ✋ `/book:sync-threads` — resolves the threads whose answer is in the FSD text, asks the BA to add the thread-only ones, and chases the rest; the person approves the thread changes.

## Done when

No answered question is still listed open.
