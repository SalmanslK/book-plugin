---
name: progress
description: >
  In a Book repository, use after a run of merges, before a status meeting, or when asked "what is left"
  (answered read-only). Brings each plan's tasks and docs/project.md up to date with what merged, regenerates
  the roll-up, suggests what the work tracker lacks, and lands it through a pull request. Not for
  plan-versus-code drift (book:check-docs).
---

# /book:progress — the task lists, from what the base branch holds

**One question:** what has merged into the base branch since the last update, and which tasks did it
deliver? The answer goes into the plans' **Tasks** sections — the only place a task's status is
written — and `docs/project.md`'s three generated tables follow — *Task progress*, *Open tasks*
and *Delivery pace* (and the *Ledgers* block) (`devtools/checks/gen-task-rollup.py`).

*The Book's command is `book`: `python devtools/book.py <command>` from the project's root.*
*No Book here?* A repository without `devtools/book.py` has no Book: say this skill works only in a repository with a Book (`/book:setup` installs one, if the person wants it), and do nothing else.

**Only the base branch counts.** `Built` means merged into it, nothing else: not a green branch, not a
deployed host, not a closed Jira issue. The evidence is read from `<base_ref>`; the working tree
is never evidence.

**The base branch takes no commits.** `CLAUDE.md`: it requires a pull request. This skill works on a
branch cut from `<base_ref>`, and its pull request into it opens only when the person asks
(CLAUDE.md, *Git*).

*The base branch is the project's `base_ref`: `python devtools/book.py config base_ref` prints it (`book init` set it from the base-branch answer). `<base_ref>` below is what it prints; the base branch is that name without `origin/`.*

**A question is answered, not acted on.** "What is left?", "where are we?", "what's open?" — read
`docs/project.md`'s *Open tasks* and *Task progress* on `<base_ref>` (`git show <base_ref>:docs/project.md`),
answer from them, say when they were last brought up to date, and **stop**: no branch, no edit, no commit. Run
`git fetch origin` first; if the fetch fails, say the answer is as old as the last fetch.
Offer the update below; run it only when the person asks to update the task lists.

---

## Steps

### 1. Start from the base branch

1. `git status --short` — **if the checkout has any uncommitted change, stop and say so.** Whose it is
   cannot be told from here, and a new branch would carry it along. Never stash or carry it.
2. `git fetch origin`. **If the fetch fails, say so and ask before going on**: the evidence is then only as new as
   `git log -1 --format=%ci <base_ref>`, and later merges are missing from it. Then
   `git checkout --no-track -b chore/docs-project-progress-<YYYY-MM-DD> <base_ref>` — a general
   refresh, so `chore/docs-<slug>` (docs/CLAUDE.md, *Which branch a doc change goes on*).
   **`--no-track`**, so a push cannot land on the base branch. Check with `git branch -vv`.

### 2. Read the evidence

```
python devtools/checks/task-evidence.py            # merged since the base branch last changed docs/project.md
python devtools/checks/task-evidence.py --since <ref>
```

It lists each pull request merged in that span — its branch, the plans it changed, the D, Q and
Jira ids it carries, the task rows already citing it — and the work branches not merged. It
reads git only and changes nothing.

It recognises Bitbucket and GitHub **merge commits** only. A host or setting that squashes or rebases (GitHub's
common choice) leaves none: an empty report there proves nothing, so take the merged pull requests from the host
(`git log --first-parent <base_ref>` shows each squash commit, its subject ending `(#<n>)`) or from the person.

### 3. Match each merged pull request to its tasks

For every pull request in the report, decide which task rows it delivered, from — in this order —
the plans it changed, the ids in its branch and commits, and its branch name against the task
text. Then:

| What the evidence shows | What to change |
|---|---|
| It delivered a task, completely | That row: `Built`, PR `#n`, **Merged** the day it merged (the report's *Merged* column) |
| It delivered part of a task | That row: `In progress`; say which part in the report, not the row |
| Feature work no task lists | A new row at the end of the table, with the next number, `Built`, PR `#n`, its Merged date — the plan's list should say what was delivered. **Never renumber a row**: every reference to a task number must keep landing (`_template.md` §9; `gen-task-rollup.py --check` wants 1, 2, 3 … in order) |
| A defect fix (a D id) | **No task row** — a defect lives in `defects.md`, not a task list — unless the plan lists the fix as a task. In `docs/defects.md` and its archive: a *Fixed* line or row whose *Fixed in* names this PR's branch gets the PR, `#n`, in its place. A D id it carries whose row is still open: report it for **`/book:raise close <id>`**, which re-verifies the fix — never close a defect here |
| Docs, tooling, a sync | **Nothing** |
| A task row cites it but is not `Built` | Correct the row, or say why it stays |

**Then recheck every task still open**, not only those the new merges reach: a merge an earlier run missed is in no
later run's span. List every merge there has been, one line each, squash merges included:

```
git log --first-parent --format="%h %as %s" <base_ref>
```

For each row not `Built`, `Dropped` or `Moved` (*Open tasks* in `docs/project.md` on `<base_ref>` lists them), look for a merge
that delivered it: by its ids and ticket key, its branch name against the task's words, and, where the task names a file
or folder, `git log --first-parent --format="%h %as %s" <base_ref> -- <path>`. **Open its diff before marking the row**: a
matching name is a lead, not evidence.

| What the recheck shows | What to do |
|---|---|
| A merge delivered it, all or part | The table above, with that merge's PR and date |
| No merge, and the work is outside this repository (a server, an account, another repository) | The row stays; ask the person in the report |
| `In progress`, with no merge and no work branch | The row stays; ask the person whether it stopped |
| No merge | Nothing |

**A task is `In progress` only with a work branch** in the report's second table carrying it.
A plan that exists only on a branch is not on the base branch: its `project.md` row says *on
`<branch>`, not merged*, and its tasks wait for its merge.

**`Blocked` stays blocked** until the plan's reason is gone — an FSD revision that writes the
section, an answered question, a merged dependency. Name the evidence when unblocking.

### 4. Regenerate — the statuses follow

```
python devtools/checks/gen-task-rollup.py
python devtools/checks/gen-task-rollup.py --check
```

It rewrites the generated tables **and sets each plan's status line and Part 1 Status from its
own-role tasks** (`[book] our_role`, default `BE`) (the rule is in the script's header), printing each status it changed. **Never set
those, or edit the generated tables, by hand** — a status that reads wrong is a task row to
correct, then rerun. **By hand:** each changed plan's Part 1 row, its PR and open-items text only (never its Status) — the PR
that completed it and its open items, one line, current state, no build story (`docs/CLAUDE.md`).

### 5. The work tracker — suggest, never write

Where the project tracks its tasks in a work tracker, compare it with the plans' Tasks and **suggest
only**. Claude never creates, edits, moves or comments on a ticket: the person does (CLAUDE.md, *Jira*).

- **Read it read-only, whatever the tool.** A Jira project set (`python devtools/book.py config jira.project`
  and `config jira.site` print it): `python devtools/book.py jira <key>` for the keys on tasks that are open, or `Built` and maybe not yet
  closed in the tracker — not every key in the plan. Any other tool, or none set: what the person gives — an export, a
  pasted list, or a read-only connector they name — and say which. Nothing to read: list only the tasks
  with no key, and say the tracker was not read.
- **The key column** is the Tasks table's ticket column (`Jira` in the template). A key goes into a row
  only when the person gives it, or the ticket itself says it tracks that task — on this branch.

| What the comparison shows | Suggest |
|---|---|
| An open task (`Not started`, `In progress`, `Blocked`) with no key | A ticket for the person to create: the title (the task's text), the plan and FSD §, the role, and the requirement ids it cites as its acceptance |
| A key in a plan that the tracker does not have | Check the key with the person; never correct it by guess |
| `Built` here, still open there | The person moves the ticket — `Built` is merged into the base branch, and the Book wins |
| Done there, not `Built` here | Nothing merged delivers it: say what is missing; the row stays |
| A ticket for work no plan lists | A task to add to its plan, or out of scope: the person decides |

### 6. Report, then land it — with agreement

Print one table: plan, task, old → new status, and the evidence (PR, branch or id), then the
feature statuses the script changed. Say how many open tasks were rechecked, and which an older merge had
delivered. List what
was **not** changed and why — a merge with no task, a branch too quiet to call progress, a
`Blocked` row left blocked — the defects to close, and the tracker suggestions, apart, as the person's
to do. Then ask before committing. With agreement: **`/book:commit`** (its review runs fresh, in a
subagent, and records the verdict; the message: *"Record task progress through `<base sha>`"*), then
**`/book:ship`** — the push and pull request only when the person asks.

---

## Never

- **Commit or push to the base branch**, or mark anything `Built` from a branch, a deploy or Jira alone.
- **Invent a PR number or a Jira key.** A key goes in only when the person gives it, or the ticket
  itself says it tracks that task.
- **Change a plan's design text** — this skill moves task statuses and feature status lines only.
  A design that no longer matches the code is `/book:check-docs`'s finding.
- **Delete a task row.** A task dropped from scope stays, `Dropped`, with the decision named; one
  carried into another plan stays, `Moved`, linking to where it went.
- **Move a task on its own judgement.** `Moved` is the owner's decision, made in the change that
  writes the task into its new plan.

---

## What next

- Drift between a plan and the code found on the way: `/book:check-docs`.
- Asks of people and decisions awaited, which no task row holds — the tickets to create among them:
  the lead's private tracker, **`/book:lead-tracker`**.
- A merged fix whose defect is still open: **`/book:raise close <id>`**.
- **In a flow** (`/book:flow`): `weekly-sweep` → done; `new-fsd-revision` → done; `qa-artifacts-changed` → done; `finish-feature` → done; `after-merge` → `/book:publish-guides`; `qa-build` → `/book:fact-check`; `status-report` → `/book:write-for`.
