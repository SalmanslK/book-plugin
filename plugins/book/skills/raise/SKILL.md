---
name: raise
description: >
  Use when a defect is confirmed or the requirements leave something open — "log this as a bug", "ask
  the BA about X" — to sort a batch (QA findings, call notes), or to close a fixed defect ("close D12").
  Writes each entry with the next free id (a batch once approved) and archives a fixed row. Drafts FSD
  comments, never posts them. Not for fixing the defect.
argument-hint: defect | question | <a list to sort> | close <D id>
allowed-tools: Read, Grep, Glob
---

# /book:raise defect | question | a list | close — each row written right

*The Book's command is `book`: `python devtools/book.py <command>` from the project's root.*
*No Book here?* A repository without `devtools/book.py` has no Book yet: say so, offer `/book:setup`, which installs one, and do nothing else.
*The base branch is the project's `base_ref`: `python devtools/book.py config base_ref` prints it (`book init` set it from the base-branch answer). "The base" below is that branch.*
*An older Book?* A Book before 1.7.0 has no `devtools/skills/`, where the scripts this skill runs live: say `/book:upgrade` brings them, and stop.

A defect or a question exists only once it is in its ledger: a finding left in a chat or a pull request
dies with it. This skill writes entries in the shape `docs/CLAUDE.md` sets (*Defects*, *Questions*,
*Ids — D, Q*), so the checks pass on the first try. It never fixes the defect and never answers the
question.

| Asked for | Do |
|---|---|
| One defect or one question | Steps 1–4 below |
| **A list** — QA findings, FE reports, review notes, a call's or an email's points | [A batch](#a-batch-sort-first-then-write-what-is-approved), then steps 1–4 for what is approved |
| **`close <D id>`** — the fix is committed or merged | [Close a fixed defect](#close-a-fixed-defect) |

**Defect or question?** A defect surprised us: the code is wrong against the FSD, an answer or its own
contract. A question is something the requirements do not settle, for the BA or the client. A
deliberate compromise is neither (the architecture guide's *Known trade-offs*); a missing requirement is
a defect only once we claimed the feature built, before that it is scope. When it is not plain which,
say why you lean one way and ask.

## 1. Take the id

```
git fetch
python devtools/skills/next_id.py
```

It reads the highest id on the base, on every branch and in the working tree, so two branches never
take the same number. **Exit 2 means it could not check** (the base is not fetched): stop and say so,
never guess a number. Re-run it just before the commit if the work took a while.

## 2. Gather the facts, never guess them

- **What is wrong or open, in one or two sentences**, and **where**: the file and line, the route, the
  screen. Open the code; do not write from memory or from a grep hit alone.
- **The FSD section** it breaks or leaves open, from the highest revision in `requirements/fsd/` — or, for a
  section a delta since it names, the newest `text.txt` among those deltas, cited `V<n> + delta <stamp>`
  ([reading the FSD](../fact-check/references/reading-the-fsd.md)). Quote the words that matter. Infrastructure, CI, tests and code quality: "No FSD angle".
- **For a question:** the decision only someone outside can make, as **one closed question in plain
  words, with no section numbers**, and **your recommendation** (what gets built unless the answer says
  otherwise). Check *Resolved* first: an answered question is not asked twice.

## 3. Write the entry

**A defect**, under *Open* in `docs/defects.md`, using the table's own columns:

- **Severity** as the ledger's key shows it; **Status** one of `Open` · `Mitigated` · `Partial` ·
  `Blocked — <Q id or party>`.
- **Where the table has Type and Source columns** (a Book from 1.6): **Type** one of `spec-divergence` ·
  `bug` · `regression` · `test-gap` · `security` · `data` · `config-infra` · `tooling-ci`, and **Source**
  as `<source>: <reference>`, the source one of `qa` · `fe` · `ba-product` · `requirement-sync` ·
  `code-review` · `audit` · `tests-ci` · `developer`: *code-review: PR #60*. What each means: the
  *Defects* rules in `.claude/book/docs.md`. The Note ends with the day found: *found YYYY-MM-DD*.
- **Where it has a Found by column instead** (an older Book): **Found by** starting with one of the fixed
  words (`Review`, `PR review`, `Spec audit`, `Requirements check`, `Test`, `Guard/CI`, `While building`,
  `QA`, `Consumer`, `Client`, `Requirement change`), then the detail: *PR review, PR #60*; the text ends
  with **its class and the day found**: *Class: api-contract · found YYYY-MM-DD*, one class from the
  table in `docs/CLAUDE.md`.
- The text short (about 600 characters): what is wrong, where, the FSD section. The investigation goes
  in the commit or the PR, not the row.

**A question**, under *Still open* in `docs/open-questions.md`, in the ledger's own shape (its
*The open questions in full* says it): a row in its summary table if the ledger keeps one, then a
`#### Q<n> · <title>` heading; `**State:** OPEN · NOT POSTED · **Posted:** — · **Answered:** — ·
**In FSD text:** not yet · **Thread resolved:** no` — the State line only, no second status line; the
question in plain words; and the recommendation line, headed with what
`python devtools/book.py config book.recommendation_heading` prints. A Book before 1.6 keeps no State
line: copy an existing question's shape. A plan
that depends on it lists the id in its open questions, and marks what it built on the recommendation
`[PROPOSED]`.

**The FSD comment** (a question for the client to answer in their document): draft it in the reply, in
plain words with the recommendation. **Never post it**: posting is `/book:sync-threads`'s, after the
person approves its plan.

## 4. Check, and say where it goes

```
python devtools/checks/check-book.py
```

It holds the status words, the Type and Source (or, in an older Book, the class and *Found by*), the question State and duplicate ids *[enforced]*. Show the person the
entry. **Which branch:** a defect the current work found or fixes stays on the work's branch; one raised
on its own goes on a `chore/docs-<slug>` branch cut from the base with `--no-track` (`docs/CLAUDE.md`,
*Which branch a doc change goes on*). Commit only when asked; the id goes in the fixing commit's message.

## A batch: sort first, then write what is approved

**The FSD stays the only source of a requirement** (the Book's rules: *The FSD is the source of truth and wins every conflict*). A point
from a call, an email or a chat is evidence that something needs asking or fixing, never an answer: a
"decision" made outside the FSD becomes a **question** with its FSD comment drafted, and it is settled
only once it is in the FSD text (`docs/CLAUDE.md`, *Questions*: `RESOLVED` needs *In FSD text*).

1. **Split the input into points**, one finding or one ask each; keep the reporter's words and where it
   came from (the source: `qa`, `fe`, `ba-product`, `developer` …).
2. **Check each against its owners**, never from memory: the FSD section (highest revision, or a delta since it), *Resolved*
   and the open questions, the open and fixed defects, the plan's Tasks and status — and the code, for a
   point that claims the code is wrong.
3. **Sort each into exactly one**, with a one-line reason:

   | Sort | When | What happens |
   |---|---|---|
   | **Defect** | The code is wrong against the FSD, an answer or its own contract, in a feature we claimed built | A row (§3 *Write the entry*) |
   | **Question** | The FSD does not settle it, or the point says something the FSD does not | A question with a recommendation, and its FSD comment drafted |
   | **Duplicate** | An open or fixed `D`/`Q` already says it | The id; nothing written. A "fixed" one that recurs is a new defect, `regression` |
   | **Scope** | A missing requirement in a feature not yet claimed built | The plan that would own it; nothing written here |
   | **Elsewhere** | A QA case, an unbuilt FE endpoint, a deliberate trade-off | Its owner named (the QA suite's own tracker, `fe-api-coverage.md`, *Known trade-offs*); nothing written here |
   | **Not a defect** | The behaviour is what the FSD says | The FSD words that show it, to send back |
   | **Unclear** | Not enough to tell | The one question to ask the reporter |

4. **Show the table and stop.** Point, sort, reason, evidence (FSD section, id, `path:line`), and for
   each defect and question the entry you would write. Write nothing until the person approves; they may
   approve some rows and not others.
5. **Write what is approved:** one `next_id.py` run, then consecutive ids from what it printed, in the
   table's order; then §3 *Write the entry*'s shapes and one §4 *Check* for the lot. Say which rows were not written.

## Close a fixed defect

The rule is `docs/CLAUDE.md`, *Defects*: when it is fixed, the full row moves to
`docs/archive/defects-closed.md` and a one-line entry goes under *Fixed* in `docs/defects.md`. **Never
delete a row, never reuse an id.**

1. **Re-verify, never close from a commit message.** Open the code the row names and the fix; name the
   test that proves it (for a bug, the one that failed first) and show it passing, or say it was not run.
   Only part fixed: the row stays open as `Partial`, its Note saying what is left. Not fixed: say so, and
   stop.
2. **Where, and when:** on the fix's own branch, once the fix and its test are written and **before
   `/book:self-review`**, so the review covers the closing change and `/book:commit` lands it with the fix.
   (Closing after the review moves HEAD and voids the READY verdict `/book:ship` needs.) A defect already
   fixed by something merged: a `chore/docs-<slug>` branch cut from the base with `--no-track`, citing
   that PR.
3. **Move the row** with the Book's script (a Book from 1.7.14), which never reads the whole archive:
   `python devtools/skills/close_defect.py D<n> --fixed-in "<branch, PR or release>" --summary "<what it was>"`
   prints the archived row and the *Fixed* line; show them, then run it again with `--apply`. From Book 1.7.22 it
   finds the row in any table under `## Open`, a ledger grouped by holder included (Book D173). Without the
   script, move it by hand into the archive's table, using that table's own columns: Status `Fixed`, and what
   fixed it in *Fixed in* where the table has it, else at the end of the Note — *Fixed in
   `fix/<id>-<slug>`* (the branch: its PR number does not exist yet; `/book:progress` puts the PR in once
   it merges), or *Fixed in PR #n* for one already merged. Keep the row's words.
4. **Add the *Fixed* line** in `docs/defects.md`, in id order (the script does this too): `- **D<n>** — <what it was, in a few
   words>. Fixed in <commit, PR or release>.`
5. **Check:** `python devtools/checks/check-book.py`. Show the moved row and the new line. Commit only when
   asked; the message names the id.

## What next

- A defect to fix now: a `fix/<id>-<slug>` branch; its commit names the id; once it is fixed,
  **`/book:raise close <id>`** on that branch.
- A batch sorted: the defects to fix, each through the `fix-defect` flow; the questions to chase.
- A defect closed: the next `/book:release-notes` lists it under *What is fixed*.
- A question that blocks a plan: the plan lists it; `/book:check-sources` before chasing the answer.
- An answer arrived: `/book:check-sources` proposes its State — `ANSWERED · THREAD ONLY` until the FSD
  text says it, `RESOLVED` once it does — and `/book:sync-sources` carries it through the Book.
- **In a flow** (`/book:flow`): `answers-arrived` → `/book:check-guides`; `qa-artifacts-changed` → `/book:progress`; `new-feature` → done, once the person approves the plan; `fix-defect` → after the row, check and fix it, then `/book:raise close`, and after `close`, `/book:self-review`; `spec-says-x` → `/book:write-for`; `dev-deploy` → done.
