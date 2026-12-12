# Capturing and deltas — Phase 4 of `/book:check-sources`

Read this only when a source **moved** (Phases 2 and 3 found a change). A check that finds nothing moved never needs it. The skill's *Blocked means stop*, *Rules* and *Report* still bind every step below.

## Phase 4 — Capture (only what moved)

**Where the capture goes.** A new snapshot and everything Phase 5 records with it are a
general refresh — docs/CLAUDE.md, *Which branch a doc change goes on* says which branch; its pull
request opens only when the person asks (CLAUDE.md, *Git*). Check the branch before
the first write.

**At most one capture per source per week** (Monday to Sunday) — the *Cadence* in
`requirements/read-me.txt`. Before capturing, run
`git fetch origin`, then `requirements status` again: its `capture:` field says whether this
week's capture is taken — on `<base_ref>`, this branch, or an unmerged `origin/chore/docs-*`
branch (an open capture counts too). Only snapshot files count — a saved
`comment-threads - <date>.md` is a record, not the week's capture. If the fetch fails, stop:
a stale `<base_ref>` cannot answer this.
`check-protected-paths.py` fails a second capture of
a source in one week, so a capture this field says is taken will not merge.

**The capture waits for the capture day** (`[requirements.sources] capture_day`, Friday unless the
project sets another). The `capture:` field says which: `not before <day>`, or `due from <day>`.

- **`due`** (the capture day or later, none this week), or the person asked to take the week's
  capture early: capture, as below; then *After a capture*.
- **`not before`**, or the week's capture is taken: **do not capture — record a delta.** Below.
  A second capture in the same week only on the person's explicit word.

### Between captures — a delta

A **Doc** in the `V<n>` scheme (the FSD, the Product Q&A) that moved — its text or its comment
threads — gets a **delta** in its own folder instead of a new version:

```
python devtools/book.py requirements delta [--folder requirements/<source>] --pdf <the live export> \
    [--threads-json <the connector's JSON> [--modified <the Doc's modifiedTime>] | --no-threads] [--save]
```

- It compares the live export with our newest `V<n>`, or with the delta after it, so each delta
  holds **only what is new since the one before**; and the threads new or replied to since the
  last read. **The threads:** for the FSD with `live_credential` set, give neither option — it reads
  them, and the Doc's `modifiedTime`, from Drive itself. Otherwise pass `--threads-json` with the
  connector's JSON, and `--modified` with the `modifiedTime` the metadata read gave (without it the
  delta records the time as *not read*). `--no-threads` only when they truly could not be read — the
  report then says *could not check* for them.
- **A Sheet** (a permissions matrix) has no delta: the command reads only a PDF, and a Sheet is read
  as CSV. A moved Sheet is reported `moved — not captured, waits for the capture day` and captured then.
- **No move, no file.** Run it without `--save` first; it prints the sections and threads that
  moved and the path it would write. With `--save` it writes
  `<folder>/deltas/<YYYY>-W<ww>/<YYYY-MM-DD HHMM> - delta.md` (UTC) and, when the text moved,
  `… - text.txt` beside it — the base the next delta compares with. Both are written once and
  never edited, like a `V<n>`; neither is a capture.
- Read the delta, not the whole Doc: its *Sections the text changed in* are Phase 3's scope, and
  its threads are Phase 1's. Record what Phase 5 can record without a snapshot, and say which plans
  the change lands on. **The commit that adds the delta files carries the body line `records delta <stamp>`** (`records delta
  2026-12-02 1430`); only a commit that carries the change into plans, guides or code carries
  `applies delta <stamp>`. The weekly reconcile counts only the `applies` lines.
- Report the source as `moved — delta <stamp>, captured at the next weekly sweep`. Until the
  capture, the FSD's *Last checked* `modifiedTime` stays where it was (Phase 1), so the next check
  reports it stale — the honest answer while our copy is behind.

Trackers (QA artifacts, FE integration bugs, the Release Plan) have no deltas: their current copy
is replaced at capture, as below.

### Capturing

**FSD, matrix and Product Q&A** — save the download as the next version,
`… - V<n+1>.pdf`, in the same folder, matching the naming exactly. **Never overwrite or
edit an existing `V<n>.pdf`**; they are the record of what we were told and when.

**QA artifacts, FE integration bugs and the Release Plan** — move the superseded copy
into that source's `backup/` folder with a date suffix, and put the new one at its
plain filename, so links to "the current document" keep working. **Not the `V<n>`
scheme**: they are fast-changing trackers, and an immutable file per check would be
noise.

Decode and verify every capture as the reference says, before treating it as good.

### After a capture — reconcile

When the new `V<n+1>` is saved, and deltas were taken against `V<n>`:
`python devtools/book.py requirements reconcile [--folder …]`, then `--save`. It compares `V<n+1>`
with the last delta's text and writes `<stamp> - reconciled into V<n+1>.md` in this week's
folder: the deltas it closes, the commits that applied each (`applies delta <stamp>`; a Book at 1.7.8 or earlier also counts a commit that only records it: check those), and anything in `V<n+1>`
that **no delta had** — missed mid-week, or **undone by the BA**. Each such difference is carried
now as any change is; an undone change that a plan already absorbed is flagged on that plan and
put back, never left silently. No delta that week, no file: Part 3's comparison is the whole story.
`requirements status` says `reconcile owed` until it is done.


Back to [the skill](../SKILL.md#phase-5--record): Phase 5 records what this phase wrote.
