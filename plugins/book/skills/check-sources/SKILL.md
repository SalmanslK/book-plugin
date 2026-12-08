---
name: check-sources
description: >
  Use before trusting an FSD section, chasing a question or releasing, or when asked whether the
  client's documents are current (the FSD and its comments, QA artifacts, Q&A, the release plan:
  requirements/read-me.txt). `all` checks every live source and leads with UP TO DATE, STALE or COULD
  NOT VERIFY. Not for carrying a change through the Book (book:sync-sources).
---

> **One source or all of them.** Named sources (or the ones a question is about): the
> phases below. **`all`** — every source with a live link: see
> [`all` — every source, verdict first](#all--every-source-verdict-first).

You are checking whether **the client's documents have moved under us**. Everything
else in this repository changes because somebody here changed it; these change on
their own, so being out of date is the default rather than an accident.

**Why it matters:** a question in `docs/open-questions.md` that looks unanswered may
have been answered weeks ago — that has happened, and chasing the client for it costs
goodwill. Worse, **a plan built on a section that has since changed is confidently
wrong**, and nothing in the code, tests or docs will contradict it. Every other skill
reasons from the snapshot, so run this **first** when requirements are in play.

*The Book's command is `book`: `python devtools/book.py <command>` from the project's root.*
*No Book here?* A repository without `devtools/book.py` has no Book yet: say so, offer `/book:setup`, which installs one, and do nothing else.
*An older Book?* A Book at 1.7.7 or earlier has no `requirements delta` or `reconcile`, and its `capture:` field names no capture day: capture as its own read-me says, and skip every delta step below.
*The base branch is the project's `base_ref`: `python devtools/book.py config base_ref` prints it (`book init` set it from the base-branch answer). `<base_ref>` below is what it prints; the base branch is that name without `origin/`.*

---

## Blocked means stop

CLAUDE.md's rule, here: **if a source
cannot be read** — the connector fails, a permission is refused, the guard refuses a step, an
export is not available — **finish reading the sources you can, then stop before Phase 4 and
tell the person** which could not be read, why, and the one thing that would unblock each
(usually the manual export below). Capture and record nothing until they answer. **Not
knowing is not the same as no change:** never report "no change" for a source you could not
open. Continue on the person's answer — the export, or an explicit "go on without it", which
the report then names as **could not check**.

---

## The sources

**Start with `python devtools/book.py requirements status`** — read-only and
offline. From `requirements/read-me.txt` (the root index,
and the **one place every live link is kept** — its *LINKS*, never hard-coded here) and the
folders beside it, it prints one line per source: its live link or what the index records
instead (none, not shared, not set up — with the reason — or a `<link>` placeholder), our
newest snapshot and its date, the folder's *Last checked* line, and whether this week's
capture is already taken; then a verdict. It fetches nothing, so every source with a live
link reads **needs a live check** — what is left for you is the live comparison of exactly
those, below. The table covers the sources this skill's capture machinery applies to.

Which sources a project has, and their folders, are `requirements/read-me.txt`'s — `requirements status`
prints them. Each is one of these kinds:

| Kind | Live | Our copy | Authority |
|---|---|---|---|
| **The FSD** | A **Doc** — **text *and* comment threads** | `fsd/… - V<n>.pdf`; deltas between captures in `fsd/deltas/`; every thread saved as `comment-threads - <date>.md` on the capture day | **Source of truth. Wins every conflict.** The BA answers *in the comments*, often without touching the text |
| **A versioned requirement Doc or Sheet** — Product Q&A, a permissions matrix if the project has one | A Doc or Sheet | `V<n>.pdf` (a Sheet is **read as CSV**, never from the PDF); deltas between captures | Below the FSD |
| **A tracker** — QA artifacts, FE integration bugs, a release plan | A Sheet or a Drive **folder** | the current copy at its plain name, superseded copies in `backup/` with a date suffix | **Not a requirement source** (below); a release plan is the delivery pace. A workbook shared with other projects: capture only your tabs (their `gid=` is in *LINKS*), each as its own CSV |

**Out of scope**, not fetched: whatever the root index marks as having no live link, and design boards
(wireframes are exported into `wireframes-V<n>/` by hand).

**Build from the highest `V<n>`**, numerically (CLAUDE.md, *Layout*).

### The FSD wins, and QA does not count as a requirement

*Which document wins* (the project's `docs/open-questions.md`) settles it: a rule
found only in a QA case or another supporting source is **a question for `open-questions.md`,
never a rule to adopt**; confirmed in the FSD, it is corroboration worth citing.

---

## Phase 1 — Get the current documents

For each source `requirements status` marked **needs a live check** (its link is in
*LINKS*; its last check is the line the command printed):

1. **The Google Drive connector**, if this session has one — it reads Docs and Sheets
   directly. Test it with one `get_file_metadata`
   call before committing to it. **If any read fails**, follow
   [`references/connector-failures.md`](references/connector-failures.md) — then stop
   for that source, per *Blocked means stop*.
2. **Otherwise, ask the person to export**: File → Download → **PDF** for a Doc,
   **CSV** for every Sheet. Give the link and where to save it, and wait.

**The QA folder is a Drive *folder*, so files can be added, not just changed.** List it
and compare the set of files; a new document is a finding in its own right.

### The FSD Doc's comment threads — every run, not just the text

The BA answers developers in the FSD Doc's comment threads, **frequently without
changing the text**, and the PDF export drops comments. The first run that reads them
typically finds questions already answered there, some the
opposite of what had been built. **A run that only diffs the text is not a complete
check of the FSD.**

- `read_file_content` on the FSD Doc with **`includeComments: true`**. The result lands
  on disk as JSON `{commentThreads: [...], fileContent: "..."}`; each thread carries
  `commentId`, `status` (`OPEN`/`RESOLVED`), a `headPost` and `replies` with
  `authorName`, `content`, `modifiedTime`. List them with
  `python devtools/skills/fsd_comments.py <json> --since <the last check> --out <scratch>` and **read
  every thread modified after the previous run** — the *Last checked* line in
  `requirements/fsd/read-me.txt`, or the newest delta's *Threads read through*.
- **Threads carry no key to their position in the text** — the `kix.…` markers and the
  `AAAC…` thread ids are unrelated id spaces. Tie a thread to a section by its wording;
  a developer's question usually quotes the rule.
- **The BA's replies are answers.** Cross-check each against `open-questions.md`'s
  *Still open* table: an answer is recorded on its question, quoted and dated, and its State proposed
  (Phase 5) — `ANSWERED · THREAD ONLY` until the FSD text says it.
  Where the reply contradicts built code it goes to `/book:raise defect`, never a silent fix.
  "Need a meeting" / "will clarify later" is recorded on the question too.
- **`RESOLVED` means the thread was closed, not that the Doc was corrected.** A
  resolved "Updated" reply should show in the text diff; if it does not, check.
- Comment activity moves `modifiedTime`/`fileSize` without changing the export. A
  metadata move with an identical PDF means **read the new comments**, not "nothing
  happened".
- **Between captures, new threads go in a delta, not a full save.** `book requirements delta`
  (Phase 4, *Between captures*) records every thread new or replied to since the last read, in
  the dated delta file — with the text's move, if any. A run with no new thread and no text move
  writes nothing.
- **On the capture day, save every thread beside the new snapshot**, so the BA's answers are part of the book: `python devtools/book.py fsd-threads --save`
  writes `requirements/fsd/comment-threads - <date>.md` (it needs `live_credential` in your
  private settings file — `devtools/README.md`, *Private settings*; without it, write the
  same file from the dump above). It prints what Phase 5 records: the Doc's
  `modifiedTime`, and the time the threads were read through — keep both in
  `requirements/fsd/read-me.txt`'s *Last checked* line as `(modifiedTime <t>)` and
  "modified after <t>", because **the next check (`book fsd-threads`) compares the live Doc
  against exactly those two**. Saving threads is a record, not a capture, and it does not
  count as the week's capture. **But record the new `modifiedTime` only when our newest `V<n>` still matches the
  Doc's text** (Phase 2 found only comment activity, or Phase 4 captured it). When the
  text moved and was not captured, leave the recorded `modifiedTime` as it was, so the
  next check keeps reporting the FSD stale until the capture — never a false all-clear.

A quick `includeComments` read on a Q&A Doc costs one call; a source kept as an uploaded file (an
`.xlsx`, say) is not comment-expanded by the reader.

## Phase 2 — Fingerprint before diffing

**Cheap check first, per source.**

- **Anything with metadata:** compare `modifiedTime` against the date our copy was
  taken. Last modified *before* our copy means **it cannot have changed** — conclusive,
  one call. Corroborate with exact byte size. This is the only fingerprint for
  spreadsheets and binaries, and the fastest for everything else. *Caveat:* our copy's
  date is its file time on disk, the download time only if it was downloaded fresh —
  where the margin is narrow or provenance unclear, extract and compare instead.
- **A folder:** its `modifiedTime` changes when children are added or removed, not when
  a child is edited. Check the children individually; if they cannot be listed, the
  folder's contents are **unverified**, not clean.
- **Text documents and PDFs:** `requirements delta` before the capture day or once the week's capture is
  taken, `fsd_diff.py` when capturing —
  [`references/diffing-and-capturing.md`](references/diffing-and-capturing.md).

**Nothing moved → stop here for that source.** That is a complete and useful answer.

## Phase 3 — Diff (only what moved)

Follow [`references/diffing-and-capturing.md`](references/diffing-and-capturing.md): the
script that diffs and sizes the sections, the noise to read past, and the four categories Part 3 uses.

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

## Phase 5 — Record

- **Answers from the FSD Doc's comments** go on the question they answer in
  `docs/open-questions.md` — quoted, dated, marked
  as from a comment. No Part 3 section: Part 3 is the text's history. A comment that
  contradicts built code is a defect, through `/book:raise defect`.
- **FSD and matrix revisions** append a section to
  `docs/project.md` **Part 3**, in the shape the existing
  sections use: the short version, the numbered categories, how the comparison was
  produced. **Part 3 keeps only the latest comparison per source**: move the one it
  replaces, verbatim, to the top of
  `docs/archive/requirements-history.md`
  in the same change.
- **QA artifact and FE integration bug changes do not go in Part 3** — they are not
  requirements. Each produces one of: a **question** in `open-questions.md` (it states a
  rule the FSD does not); a **note on the feature's plan** (confirmed by the FSD, and it
  adds a test worth having); a **defect** (`/book:raise defect`) for an FE-reported bug confirmed
  against our code (a person triages each entry); or **nothing**.
- **Product Q&A changes** that answer an open question are recorded on it, quoted and dated, and its
  State proposed like a thread's: answered outside the FSD text is `ANSWERED · THREAD ONLY`, never
  *Resolved*.

**Each question's State**, where the ledger keeps them (a Book from 1.6: the *Questions* rules in
`.claude/book/docs.md`): from the threads read this run, propose each live question's next State —
`OPEN · NOT POSTED` (no thread), `OPEN · POSTED` (a thread, no answer: **Posted** is its date and id),
`ANSWERED · THREAD ONLY` (answered in the thread, not in the FSD text: **Answered** is the date and the role;
it moves under *Answered, waiting for the FSD text*), or `RESOLVED` (the highest revision's text says it:
**In FSD text** is `V<n> §x`; it moves to the archive with one line under *Resolved*). A question with no
State line gets one. Show every proposal and write them only on the person's word; then list **what to
post** (NOT POSTED questions), **what to ask the BA to add to the text** (THREAD ONLY) and **which threads
to resolve** (RESOLVED with **Thread resolved:** no) — posting and resolving nothing yourself.

Then check what any change lands on: **an open question now answered** — its proposed State (the
highest-value outcome of the skill); **a plan built on a changed section** — flag it,
do not rewrite it in this pass; **a contradiction with built code** — a finding against
the code or a new question, **never against the PDF**; **the delivery schedule**, if
scope moved.

---

## Rules

**Never edit anything in `requirements/`.** Add a new snapshot or a new delta file; change
nothing already there — a delta, a delta's text and a reconcile record are written once by
`book requirements delta|reconcile --save` and never edited. Two exceptions: a tracker's current copy, replaced at capture after its predecessor
moves into `backup/` (Phase 4 — the guard names those files exactly); and the
`read-me.txt` files, in two places: a link in the root file's *LINKS*, when the
link itself changes, and a folder's one **`Last checked:`** line, which each run
**overwrites** with its date and outcome — captured `V<n>`; unchanged; moved, delta
`<stamp>` recorded, captured at the next weekly sweep (the `modifiedTime` left at the last
capture's); `moved — not captured, waits for the capture day` (a source with no delta); or could not check. A check that found nothing leaves only that line and the commit. **Never
append a dated note** — what a revision changed goes in Part 3, what a
comment answered goes on its question.

**A file put in `requirements/` by mistake, or a snapshot to replace, is the person's.** The guard
refuses a session every change there but a new file, so say what to move or replace and leave it to them
(Book D175); never work around the refusal.

**A design showing something the FSD does not specify is not a requirement.**

**Where the FSD contradicts itself**, precedence does not help: a question for
`open-questions.md`.

---

## Report

1. **Which sources were checked**, and which could not be reached — and why
2. **The fingerprint** per source — ours versus current
3. **Moved or not.** If nothing moved, stop here
4. **What changed**, in the four categories, with section numbers
4a. **What the comment threads say** — threads new or replied-to since the last run,
    and which questions they answer. "No new threads" is a result. Where they could not be read (no Drive
    connector and no `live_credential`, so only a PDF export, which drops comments), the result is
    **`could not check — threads: <why>`**, written where the person reads it, and the run is not called
    complete; leaving the threads out silently is never a result (the Book's rules, *Blocked means stop*)
5. **What it lands on** — questions answered, plans affected, contradictions with built
   code, schedule impact; the States proposed, and what to post, ask to add or resolve
6. **What was captured or recorded** — new snapshot filenames and the Part 3 section added; or the
   delta written (its stamp and path) and the capture day it waits for; and any reconcile record,
   with what no delta had

---

## `all` — every source, verdict first

When the question is "is everything current" — and as the weekly sweep:

1. **Run `requirements status`, then the phases for every source it marks *needs a live
   check*** — not a subset picked in advance. Its own verdict is never the answer: it read
   only the repository. Unreachable sources are reported to the person before anything is
   captured or recorded, per *Blocked means stop*. A source it lists as `not configured`
   (a `<link>` placeholder) has no live link: report it as `no live link — nothing to
   check` (with the person to supply one if its folder holds snapshots); it counts in
   neither `STALE` nor `COULD NOT VERIFY`, nor does `none`, `not shared` or `not set up`.
2. **Lead with one verdict line**, before the report, once every live check is done:
   - **`UP TO DATE`** — every source was read and matched its snapshot.
   - **`STALE — <n> source(s) moved`** — name them.
   - **`COULD NOT VERIFY — <n> source(s) unreachable`** — name them and why. **Never
     round this down to `UP TO DATE`.**

   In more than one bucket: lead with the worse. `STALE` and `COULD NOT VERIFY` both
   outrank `UP TO DATE`.
3. **Then the full report** — the verdict is a top line, not a replacement.
4. **A changed FSD section**: `/book:impact` on that section names the modules, plans and
   tests it lands on; a change no plan covers is a new item.

---

## What next

- A changed FSD section: `/book:impact` on it; a plan built on it is flagged, not rewritten here.
- Captures or records made: commit them on the general-refresh branch; its pull request opens
  only when the person asks.
- The whole knowledge base must follow a new revision: `/book:sync-sources`.
- **In a flow** (`/book:flow`): `weekly-sweep` → each moved source's flow, then `/book:progress`; `new-fsd-revision` → `/book:impact`; `answers-arrived` → `/book:impact`; `qa-artifacts-changed` → `/book:raise`; `new-feature` → `/book:plan`; `spec-says-x` → `/book:fact-check`; `after-merge` → done; `qa-build` → `/book:progress`; `new-project` → the `new-feature` flow.
