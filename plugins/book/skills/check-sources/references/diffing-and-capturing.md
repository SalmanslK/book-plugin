# Diffing a moved source, and capturing it

Loaded by [`../SKILL.md`](../SKILL.md) only once Phase 2's fingerprint says a source moved.
PDF reading follows [Reading the FSD](../../fact-check/references/reading-the-fsd.md): print,
never write — the guard refuses `pdftotext` with an output file. The scripts below are the
project's, in `devtools/skills/`; a Book before 1.7.0 has none — `/book:upgrade` brings them.

## Between captures: the delta command does it

Before the capture day, or once the week's capture is taken, `python devtools/book.py requirements delta --pdf <the download>` (SKILL.md,
Phase 4) compares the download with our newest `V<n>` — or the delta after it — and prints the sections
that moved. Its output is the fingerprint and the diff; read its *Sections the text changed in* and its
*Text diff*, and skip the rest of this page to *Reading the diff*.

## On the capture day: one script for counts, sections and the diff

`OLD` is the committed `V<n>.pdf`; `NEW` is the download, saved in the session's scratchpad (never in
the repository) until Phase 4 captures it:

```
python devtools/skills/fsd_diff.py "<OLD>" "<NEW>" --out <scratch>
```

It writes into `<scratch>`: `old.txt` and `new.txt` (`pdftotext -raw`), `sections.txt` — every body
heading whose line count or title changed, table-of-contents lines and front matter left out — and
`body.diff`, with page numbers stripped. **Identical counts and an empty `body.diff` mean the text has
not moved** — say so and go on (the threads may still have: SKILL.md, Phase 1).

**A metadata move is what to act on, not the table of contents.** A contents page can match exactly
while the Doc grew inside existing sections. When `modifiedTime` moved since the last capture, run the
script even if the page count is the same.

## Reading the diff

- **Expect noise.** A paragraph that shifts across a page boundary shows as a move with no content
  change. Read past it; a reordered table row is usually `pdftotext`, so confirm it against the Doc's
  own text (`fsd_comments.py --out` writes it as `fsd-live-doc.txt`) before recording it.
- **Read `sections.txt` as well as the diff.** A section that grew from one line to a hundred reads as
  an unremarkable run of additions; a section that shrank is nearly invisible in hunks. The sizes show
  both.
- **"Nothing outside §X moved" is a claim to verify**, not to infer: check it against `sections.txt`.
- **A heading inserted renumbers the ones after it** — note it; it is a rename list, not new scope.

Sort real changes into the categories `docs/project.md` Part 3 uses:

1. **New requirements** — sections that did not exist
2. **Corrections to wrong text** — a rule whose meaning changed
3. **Renames and rewording** — same meaning, different words
4. **What did *not* change** — especially sections we are waiting on. **"§x is still empty" is a
   finding**, and the one that affects the schedule.

## Capturing the download

**Decode straight to disk, never through an intermediate text file.** A Doc's PDF export comes back
from a connector as base64 in the tool result: write it with a script that reads the tool's own saved
output and decodes directly to the destination path. Re-pasting base64 by hand can produce a file with
the right size and broken content.

**Verify every capture:** a PDF must open with `pdftotext … -`, an `.xlsx` must unzip cleanly, and the
specific text the diff found must be present in the saved file.
