---
name: sync-threads
description: >
  Use when the FSD's comment threads should catch up with the Book — "update the FSD comments", "chase
  the BA", "sync the FSD threads with the open questions". Changes nothing before the person approves.
  Not for reading answers in (/book:check-sources).
argument-hint: "[a section, a thread or a question id to limit it to]"
allowed-tools: Read, Grep, Glob
---

# /book:sync-threads — the FSD's threads, true to the Book

*The Book's command is `book`: `python devtools/book.py <command>` from the project's root.*
*No Book here?* A repository without `devtools/book.py` has no Book: say this skill works only in a repository with a Book (`/book:setup` installs one, if the person wants it), and do nothing else.
*The base branch is the project's `base_ref`: `python devtools/book.py config base_ref` prints it (`book init` set it from the base-branch answer). `<base_ref>` below is what it prints; the base branch is that name without `origin/`.*

The BA and the client read our questions, and answer them, in the FSD Doc's comment threads. This skill
keeps those threads true to what the Book knows now and in step with `docs/open-questions.md` and its
archive, `docs/archive/questions-resolved.md`: the Book's one question tracker (the project's
`docs/CLAUDE.md`, *Questions*). **Every run is Review → Propose → Approval → Execute → Verify, and nothing
is posted, resolved, reopened or written before the person approves the exact plan.**

**Violating the letter of the approval gate is violating its spirit.** "It's obviously done", "it's only a
reminder", "they're in a hurry", "just the easy ones first" are all the gate. The first change to the FSD
or to a question record happens after the person says yes to the list that names it.

## 1. Read the sources (read only)

- **The live threads, every one, read only.** Today's `requirements/fsd/comment-threads - <date>.md`,
  if `/book:check-sources` saved one (a delta is not enough: it holds only the threads new or replied to
  since the last read); otherwise the
  Drive connector's `read_file_content` with `includeComments: true`, then
  `python devtools/skills/fsd_comments.py <json> --since 1970-01-01 --out <scratch>` and read
  `<scratch>/fsd-comments-all.txt`. Never `fsd-threads --save` here (it writes into `requirements/`), and
  never an old export. A Book before 1.7.0 has no `devtools/skills/`: `/book:upgrade` brings it.
- **The States `/book:check-sources` proposed**, when it ran today: its lists of what to post, what to ask
  the BA to add to the text and which threads to resolve are this skill's starting point — start from
  them, do not derive them again.
- **The questions**: `docs/open-questions.md` and `docs/archive/questions-resolved.md`.
- **The evidence**: decisions recorded in the Book, each plan's Tasks and the requirements register
  (`docs/requirements/`) for what is built, the release notes for what reached a test release, and the
  defects ledger (`docs/defects.md`) for QA findings.
- **A way to post**: a tool or connected service that can post, resolve and reopen FSD comments, if the
  session has one. Without one, the person posts what you hand over (step 5).

**Blocked means stop.** The live threads cannot be read (no saved file, no Drive connector, no export): say so and
stop. Never plan from the question ledger alone: a thread you have not read may already hold the answer.

## 2. Decide each thread

For each question, by its **State** (`.claude/book/docs.md`, *Questions*), one action with its evidence:

| State | Action |
|---|---|
| `OPEN · NOT POSTED` — no thread | New comment on its section (a question not yet in the ledger goes through `/book:raise` first) |
| `OPEN · POSTED`, nobody has followed up | Follow up |
| `OPEN · POSTED`, a follow-up is already in the thread | Reply exactly **Reminder** |
| `ANSWERED · THREAD ONLY` — answered in the thread, not in the FSD text | Ask the BA to add the answer to the FSD text; **keep the thread open** |
| `RESOLVED` (the highest `V<n>` says it) with **Thread resolved:** no | Reply with the outcome, then resolve |
| A resolved thread whose matter is back (a defect, a changed decision) | Reopen with a short reason |
| A thread and its question disagree (one closed, one open; different answers) | Flag the conflict under **Needs clarification** |
| Current and correct | No action |

**States are `/book:check-sources`'s to set.** This skill changes only a question's **Posted** (date and
thread id) and **Thread resolved** after acting; a State that looks wrong goes under **Needs
clarification**, for check-sources' next run.

An assumption or a Recommendation is not an answer. Where the evidence is unclear or two sources disagree,
propose no resolution: list it under **Needs clarification**.

## 3. Write each comment for the business reader

One to three short sentences: what is decided or built, in the client's words; what we still need, as one
clear question; whom we need it from, if known. No pull request, commit or branch, no D or Q id, no tool
name, no "merged to dev" (write "built; it will be in the next test release"). Keep the thread's
question and meaning.

## 4. Show the plan and stop

Every section present, "none" where empty:

```
FSD threads — proposed changes (nothing done yet)

Resolve: <section, the thread's first words> — evidence — the reply to post first
Reopen: <section, thread> — evidence — the reply
Follow up: <section, thread> — the wording ("Reminder" where a follow-up exists)
New comments: <section> — why — the wording
Questions: <Q id> — the Posted or Thread resolved change — why
Needs clarification: <item> — what conflicts or is missing
No action: <threads or questions> — why
```

Take the person's changes, show the plan again, and act only on what they approve. An item found later
goes back to this step.

## 5. Do only what was approved

- Post, resolve and reopen through the tool or service, where there is one. Without one, hand the person
  each approved item in order: the section, the thread's first words, the exact text.
- Change `docs/open-questions.md`, or for a resolved question its entry in `docs/archive/questions-resolved.md`
  (**Thread resolved** only), only as approved (**Posted**, **Thread resolved**), in the shape
  `.claude/book/docs.md` sets, on a `chore/docs-<slug>` branch cut with `--no-track` from `<base_ref>`
  (`docs/CLAUDE.md`, *Which branch a doc change goes on*); commit with `/book:commit` only when the
  person asks.
- Never change the FSD's text, a requirement or any other document.

## 6. Verify

Read the live threads and the question files again, then report each approved item done or not (and why),
that each thread's state matches its question, and that nothing was posted twice or entered twice.

## Red flags — back to step 4

- Posting or resolving "the obvious ones" before the plan is approved.
- A new paragraph where a follow-up exists: the reply is **Reminder**.
- A comment naming a PR, branch, commit, D or Q id, or a tool.
- Resolving on our own assumption, or writing an answer the client has not given.
- Editing the question files "while you're there", or starting a new list of questions.

---

## What next

- **Approved and done:** `/book:check-sources` picks up the BA's answers on its next run.
- **A new question:** `/book:raise question` writes it before its comment is posted.
- **In a flow** (`/book:flow`): `answers-arrived` → done.
