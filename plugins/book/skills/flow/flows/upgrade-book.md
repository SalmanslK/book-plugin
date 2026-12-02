# upgrade-book

**G2 · Book upkeep.** **Trigger:** a new boilerplate version.
**Packs:** none.

## Steps

1. ✋ `/book:upgrade` — the report; each `CONFLICT`, `REMOVED`, `DROPPED` and `UNKNOWN` file with the person; then apply, in
   reviewable commits.
2. ⏸ `/book:self-review` — in a fresh session or a subagent; until READY.
3. ✋ `/book:ship`.

## Loops

- ⟲ step 2 until READY, at most 3 rounds.

## Done when

Merged, and `book verify` is READY.
