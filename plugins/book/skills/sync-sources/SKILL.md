---
name: sync-sources
description: >
  Use when the whole Book must catch up with the client's requirements — "sync the docs with the new
  FSD", "a new FSD version landed". End to end: refresh the sources, record answers, defects and
  questions, carry each FSD change into plans, FE guides and QA suite, then check. Not for one step alone.
---

# /book:sync-sources — requirements → docs → code

This skill **orchestrates** the other skills of this plugin; it does not replace them. Each phase names the
skill that owns it: load that skill and follow it. What this file adds is the **order** of the phases, the
**handoffs** between them, and how to run it without re-reading the same docs three times (a full run spends
millions of subagent tokens). Read [`references/parallel-agents.md`](references/parallel-agents.md) before
fanning out to subagents. Its helper scripts are the Book's, in `devtools/skills/`, run from the repository root.

*The Book's command is `book`: `python devtools/book.py <command>` from the project's root.*
*No Book here?* A repository without `devtools/book.py` has no Book yet: say so, offer `/book:setup`, which installs one, and do nothing else.
*The base branch is the project's `base_ref`: `python devtools/book.py config base_ref` prints it (`book init` set it from the base-branch answer). `<base_ref>` below is what it prints; the base branch is that name without `origin/`.*
*An older Book?* One before 1.7.0 has no `devtools/skills/`: say `/book:upgrade` brings it, and stop.

## Why this order

1. **Requirements first.** Every later judgement is "does X match the FSD"; an audit against a stale snapshot
   gives confident, wrong findings.
2. **Content before structure.** `/book:check-consistency` never opens the FSD or the code to settle a tie; on docs
   that are behind the FSD it yields docs that are consistently wrong.
3. **Consistency before trimming.** It decides which document owns each fact; only then can `/book:trim` delete
   the other copies.
4. **Code last.** `/book:fact-check` traces FSD → plan → code → tests, so the plans must have stopped moving.

## Modes: the cheapest one that answers the question

| Mode | Phases 2–4 read | When |
|---|---|---|
| **delta** (default; the mode's name, not a requirements delta) | Docs changed since the last sync, plus docs that cite an FSD section that moved in this pass | A new FSD version, a run of merges |
| **full** | Every living doc (about 3× the cost) | First run, a long gap, or when asked |
| **verify-only** | Nothing; skip Phases 2–4 | Synced recently; only "does the base branch minus QA match the FSD?" |

**The last sync** is the line `**Last requirements sync:**` under `project.md` Part 3: date, base-branch commit,
mode, tokens. Every pass rewrites it (wrap-up). The changed-docs set is what changed under `docs`, `CLAUDE.md` and
`README.md` since that commit (`book sync-plan` lists it) **plus** every doc citing a section the FSD change list
names. No such line: run **full**; never search merge messages for "sync".

**Skip rules** (`sync-plan` prints them with its counts and decides none; you confirm each and say which applied):

- **Phase 2:** no source moved, no thread brought a new answer, **no delta still unapplied**, and
  `requirements status` shows no reconcile owed.
- **Phase 3:** the changed-docs set is empty and `id_status.py` and `check-book.py` are clean.
- **Phase 4:** the last trim is under two weeks old (`git log -i --grep trim -1 --format=%cs`; none found or unsure:
  ask) and the changed-docs set is under about 10 files.
- **Phase 5 is never skipped**; it is the question about code.

## Phase 0 — Preflight

- **`python devtools/book.py sync-plan`** (`--mode full|verify-only` when asked). Read-only: it fetches, then prints
  the checkout's real state, the pinned `<base_ref>` SHA, the last-sync line, the suggested mode, the changed-docs
  set, QA's deployed commit, the base branch minus QA and the skip rules. Work from its SHAs; if the base moves
  mid-run, say so and never silently re-base. A Book at 1.7.7 or earlier pins `origin/dev`: a base other than dev
  needs `/book:upgrade` first.
- **The QA baseline is the commit deployed on the QA server**, never the `qa` branch. With the deploy pack,
  `sync-plan` reads it through `book deploy status --target qa` and prints a `→ baseline:` line: *from the ledger,
  NOT a live read*; say so and ask the person to confirm. None (no pack, or no ledger record): **ask for the QA
  commit** (the last QA build's release notes name it) and use it for Phase 5.
- **Branch.** A sync is a general refresh: docs/CLAUDE.md, *Which branch a doc change goes on*, sends it to the base
  on its own branch: `git checkout --no-track -b chore/docs-sync-<yyyy-mm-dd> <base_ref>`. Someone else's work in
  the checkout: use a worktree and say so.
- **Commit once per phase; push nothing until wrap-up, and then only when asked.** Phase commits follow
  `/book:commit`'s grouping and messages without its review: the review comes once, at wrap-up.
- **Say the mode** in one line, with the changed-docs count.

## Phase 1 — Requirements refresh, then answers, defects and questions

1. **`/book:check-sources all`** owns the refresh: metadata, diffs, deltas or captures, comment threads, and the
   snapshot, Part 3 entry, `Last checked:` lines and thread answers it writes. Already run this session: reuse its
   report if it covered every source. Do not diff, save threads or capture again.
2. **The FSD change list** is the Part 3 entry it just wrote. **Between captures** it is every delta since the
   newest `V<n>` that no commit has **applied** (`git log -i -F --grep "applies delta <stamp>"`; a commit that only
   records it does not count), each holding only what is new since the one before. **On the capture day** it is the
   Part 3 entry **plus** the reconcile record: what no delta had, and every delta against the previous `V<n>` that
   no commit applied. `fsd_diff.py OLD.pdf NEW.pdf --out <scratch>` covers what it does not: a pass spanning two or
   more revisions, or a section's size. A heading inserted renumbers the ones after it; note it.
3. **Read every comment thread new since the last check**, in the deltas or `comment-threads - <date>.md`; the BA
   answers there without editing the text.
4. **A big new section:** a **sonnet** agent reads it from the scratch copy and returns a dense summary and its
   ambiguities, so the main context never loads a thousand lines of FSD.
5. **Verify against the code before logging a defect:** one read-only **Explore** agent, one numbered list,
   `path:line` evidence. New text or a comment that contradicts built code is a `defects.md` row; FSD text against a
   BA comment is a **question** in `open-questions.md`.
6. **Sweep open questions and defects:** `python devtools/skills/id_status.py` (candidates only; a duplicate D or Q
   id is `check-book.py`'s), then one **sonnet** agent for what a script cannot: a question answered by new text, a
   defect fixed in code but still *Open*.
7. **Record what check-sources did not.** Show the person its lists of what to post, ask the BA to add and resolve
   (`/book:sync-threads` acts on them). Add the defects and questions of steps 5–6 through `/book:raise`, as one
   batch, **allocating every new id yourself**, never in parallel. A source reported `moved — delta <stamp>,
   captured at the next weekly sweep` has no new snapshot: Phases 2–5 work from that delta, **every commit that
   applies it carries the body line `applies delta <stamp>`** (one line per stamp; one that only records it carries
   `records delta <stamp>`), and the report says the capture is pending.
8. **Renumbering:** code comments and tests in their **own** commit, then the build and the API-contracts check.
   Living docs are renumbered in Phase 2. Leave alone: `project.md` Part 3, `docs/release-notes/`,
   `docs/archive/`, `docs/Audit/` (`/book:fact-check` regenerates it).

Commit. Lead with the refresh verdict, as `/book:check-sources all` orders.

## Phases 2–4 — one agent per area, kept across all three

The biggest cost is re-reading the same files three times. Start **one agent per area** at Phase 2 and **keep it
across Phases 2, 3 and 4 with SendMessage**; its files are already in its context.

- **Areas (full mode):** **A** `project.md`, `defects.md`, `open-questions.md`, root docs; **B** architecture,
  system overview, infra plans, `api-conventions.md`, FE coverage; **C** core module plans and guides; **D** the
  other module plans and guides, and the QA suite. Delta mode: two or three areas on the same lines.
- **A context nearly full** (about 350k tokens): a fresh agent for the next phase, briefed with the previous
  phase's report, not the files.
- **Model tiers:** judgement on the main model; applying an approved list on **sonnet**; code lookups on **Explore**.

### Phase 2 — Propagate each FSD change into the docs that own it

Each agent gets this revision's and the previous one's change list, traces each item into the feature plan and its
Tasks, `project.md` Part 1, `open-questions.md`, the FE guide, the QA suite, the system overview and
`authorization.md` if permissions changed. It reports `file:line`, current text, proposed text and source, then
applies the fixes to its own files.

- **FE guides describe shipped code only**: a gap by its defect id, never a logged defect called fixed.
- **A built module's plan** notes the change and points at the defect; an unbuilt plan absorbs it, tasks included.
- **A new FSD self-contradiction** becomes a question, not a quiet choice.
- **The requirements register** (`docs/requirements/`): each row whose FSD section changed in substance, and was
  verified on an older revision, becomes `REVERIFY` until `/book:fact-check` re-checks it; its *FSD* cell's versions
  run to the new revision where the words did not change. A requirement the revision adds is a new `NOT_BUILT` row;
  one it removes keeps its row and id, the Note naming the revision; the register has no *removed* status, so ask
  which one the project uses (`.claude/book/docs.md`, *Requirements register*).
- **Rules files** (CLAUDE.md, the skills): factual corrections go to the person first.

Commit.

### Phase 3 — `/book:check-consistency`: Review, then Harmonize the safe items

1. **Checks first:** `id_status.py` and `check-book.py`; each agent gets its share as known candidates, so it reads
   for contradictions and duplication, not ids and links.
2. **Each agent audits its files**, grepping the whole set for its concepts, and reports **SAFE / RECOMMENDED /
   NEEDS A DECISION**, about 60 findings at most, contradictions first.
3. **Items that need the code** go to Phase 5; record their ids.
4. **Agents apply their SAFE findings.** RECOMMENDED and every decision go to the person **in one message**, each
   with a suggested answer.
5. **After the decisions,** each agent gets its approved items. **Allocate new ids and renamed anchors centrally
   first**; route cross-area leftovers once the owner has finished.
6. **`check-book.py` passes**: every link and anchor resolves, every doc has an owner. Commit.

### Phase 4 — `/book:trim`

The same agents apply the trim's **"Apply directly"** column only. Removals, merges and cross-file moves go to the
person; REVIEW items are routed onward. Compress only obvious verbosity in the project's record (*Resolved*, Part 3,
`defects.md` rows). Afterwards `heading_guard.py --since HEAD --claims` reports 0 headings and 0 claims lost and
`check-book.py` passes. Commit.

## Phase 5 — Verify the base branch minus QA against the requirements

1. **Sort the range:** `python devtools/checks/task-evidence.py --since <qa>` lists every PR merged since the QA
   baseline with the plans and D, Q and Jira ids it touched; split docs-only from code-carrying with `git diff --stat`
   per merge. It sees merge commits only: if `sync-plan`'s range has more commits than its merges explain (squash or
   rebase), or the list is empty, take the modules from `git log --first-parent <qa>..<base_ref>` and `git diff
   --stat`, and say so.
2. **`/book:fact-check`** against the current FSD, scoped to the modules the code touches and the modules whose FSD
   sections changed in this pass. Skip specified-but-unbuilt modules.
3. **`/book:check-docs`** on the same modules, every finding held back for code evidence.
4. **Every mismatch** becomes a defect or a question through `/book:raise`. Code fixes happen on their own branches.

Commit.

## Wrap-up

1. **Record the pass first:** rewrite the `**Last requirements sync:**` line under `project.md` Part 3 —
   `<date> · <base branch> <short sha> · <mode> · <tokens>`, measured through Phase 5 — and commit it, so the commit
   reviewed below is the commit the PR opens. A Book at 1.7.8 or earlier reads only `· dev <sha>`: write `dev`.
2. **`sh devtools/checks/ci-local.sh`**: for a docs-only pass its `checks` tier. A Phase 1 renumbering commit that
   touched code raises the tier to build and tests; **check the skip count**.
3. `/book:self-review` in a fresh session or subagent, never the session that wrote the phases, then `/book:ship` on
   the same commit (add the baseline SHAs `sync-plan` pinned); push and PR only when asked. Any later commit needs
   both again.
4. Offer `/book:publish-guides` if an FE guide changed, and `/book:progress` if tasks moved.
5. **The final report goes outside the repository**, to the person's own folder for reports or a path they name.

## The final report

- **Baseline:** branch, SHAs, mode, the FSD version reached, the skip rules that applied.
- **Per phase:** what it found, changed, and its commit.
- **Numbers:** sources checked, threads read, questions answered and raised, defects logged, fixed and renumbered,
  findings by bucket, links checked and broken, lines removed.
- **Tokens, by phase:** each subagent's total from its completion notice plus the session's own, measured, not
  estimated. The total through Phase 5 is on the last-sync line; the wrap-up's own is reported here only.
- **Decisions** the person made, one line each.
- **Still open:** BA questions, defects from this pass, routed REVIEW items, anything that could not be checked.

## Never

- Edit anything in `requirements/` that `/book:check-sources`' *Rules* do not allow.
- Fix code in this pass: log it.
- Report "no change" for a source it could not reach: report "could not check".
- Resolve a contradiction by deleting one side.
- Let two agents write the same file at the same time.
- Put the run's report in the repository.

## What next

- The pull request, when the person asks; then `/book:publish-guides` and `/book:progress` where the wrap-up offered them.
- Each mismatch Phase 5 logged: its own `fix/D<n>-…` branch later, never in this pass.
- **In a flow** (`/book:flow`): `new-fsd-revision` → `/book:check-guides`; `answers-arrived` → `/book:raise`.
