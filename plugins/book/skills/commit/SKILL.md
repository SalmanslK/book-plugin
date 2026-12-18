---
name: commit
description: >
  In a Book repository, use when the user asks to commit ("/book:commit", "commit this") on a work branch.
  Reviews the branch first, stops on blockers, then commits in logical groups with short messages in the
  project's style. Never on a protected branch.
---

Follow these steps exactly.

*The Book's command is `book`: `python devtools/book.py <command>` from the project's root.*
*No Book here?* A repository without `devtools/book.py` has no Book: say this skill works only in a repository with a Book (`/book:setup` installs one, if the person wants it), and do nothing else.

*The base branch is the project's `base_ref`: `python devtools/book.py config base_ref` prints it (`book init` set it from the base-branch answer). `<base_ref>` below is what it prints; the base branch is that name without `origin/`.*

## Step 0 — Where you are

`git branch --show-current`. On a protected branch (`python devtools/book.py config --json protected_branches`), **stop**: CLAUDE.md
forbids committing there. Say so and offer `git checkout -b <branch>`, which keeps
the changes. A detached HEAD (it prints nothing) is no work branch either: **stop**, say so and offer
`git checkout -b <branch>`.

## Step 1 — Code review

Take the fingerprint of what is about to be committed:

```bash
python devtools/book.py fingerprint
```

It fetches, then hashes the change against `<base_ref>` — committed, uncommitted and
untracked — the same command `/book:self-review` prints its `Fingerprint:` from, stacked
branch or not. **It must print a hash**: a failed fetch or no merge base stops here, and
you say so. The READY review's `Fingerprint:` is what Step 5 records the verdict with. Never
hash the diff by hand.

**A review that already passed counts:** a `READY` verdict from a `/book:self-review` run in a fresh
context (a subagent's output in this conversation, or one the person pasted from another session)
whose `Fingerprint:` line equals this hash. Say so in one line and go to Step 2. (Before the commit
there is no stored verdict to read: `book reviewed` records nothing on an uncommitted tree.) A verdict
with no `Fingerprint:` line does not count. Anything else — no verdict, a different fingerprint, a
`NOT READY`, or a review run inline in the session that wrote the change — run the `book:self-review` skill **in a subagent** (CLAUDE.md, *Git*) and wait for its full output.

- **"NOT READY – Fix blockers before submitting PR"**: show the blockers and
  **stop**. Do not commit.
- **"READY – Safe to submit PR"**: continue.
- **The review stopped without a verdict** (it was blocked — an FSD section it could not
  read, a fetch that failed): relay what blocked it and **stop**. No verdict is not a
  READY.

**The review guards the push, not each commit.** `book pr open` refuses a pull request without a
READY verdict for its HEAD, so a recipe that commits several times and reviews once at its end —
a recipe that commits once per phase or step (`/book:sync-sources`, `/book:upgrade`) runs
`/book:self-review` and `/book:ship` at its end — skips this step for those commits: say so in one line and go to Step 2.
Such a commit skips Step 5 too: there is no review fingerprint to record. Outside such a
recipe, review here: a commit the person asked for alone is the change they are about to push.

## Step 2 — Test, once, then group by concern

**Tests first, once, before any commit** (CLAUDE.md, *Building and testing*).
`python devtools/book.py impact --ci` prints `tier=`, `filter=` and `reason=` — never
work a tier out by hand:

Read each command with `python devtools/book.py config commands.build` (`commands.test`,
`commands.integration`): the merged settings, never the raw file. An empty line is an empty command.

| Tier | Run |
|---|---|
| `checks` | no build or tests; say so |
| `build` | `[commands] build`, then `[commands] test` |
| `modules`, `full` | `[commands] build`, then `[commands] test`, then `[commands] integration` with the printed filter passed as the `FILTER` environment variable: `FILTER=<filter> sh -c "<integration command>"` (as `ci-local.sh` does) |

A command the Book leaves empty (`""`, a project with no stack) is **N/A**: say so, never report it as passed,
and the rules below apply only to commands that exist.

Read the executed, passed and skipped counts (`tests/CLAUDE.md`):
a failure, an integration skip, or `0` executed **stops here** — nothing is committed. If
`book impact` fails, say so and stop.

Then `git status` and `git diff --stat`. **One logical concern → one commit.** Several
(an application fix + new tooling + docs) → several commits, each independently
meaningful, in this order:

1. **Application code**, grouped by the fix or feature it belongs to
2. **Tests** for that code, wherever the stack keeps them
3. **Tooling / skills** (`.claude/`, `devtools/`, config)
4. **Documentation** (`CLAUDE.md`, `docs/`, README)

Two exceptions keep a group together: a behaviour change and **the doc that owns
it** go in the same commit (CLAUDE.md, *Features*), and so do
a migration and its regenerated ERD.

**A general doc refresh is not this branch's** (docs/CLAUDE.md, *Which branch a doc change goes on*).
If a doc group holds one, leave it uncommitted, name it in the Result, and offer
`git checkout --no-track -b chore/docs-<slug> <base_ref>` for it.

For each group: `git add` only its files, write its message (Step 3), commit
(Step 4). The Step 1 review and the tests covered the whole change; neither is repeated per group.

## Step 3 — The message

`git diff --cached --stat`, then one line that:

- is under 72 characters, imperative, and says **what** changed, not how
- **follows the style `git log -5 --format=%s` shows** (no type prefix where the log has none; keep `feat:`/`fix:` where it uses them)
- on a `fix/*` branch, carries the `D`/`Q` id or the Jira key **in every commit** —
  tests, tooling and docs groups too; the commit-msg hook refuses one without
  (`… (D1)`, `… (PROJ-310)`). Elsewhere, the id when the commit fixes or answers one
- has **no** body (the one exception: `applies delta <stamp>` or `records delta <stamp>` lines, for a commit
  that carries or records a requirements delta) and no trailer but the attribution below

**Attribution is the person's and the project's choice, never this skill's.** `python devtools/book.py config
commits.attribution`: `allow` keeps whatever attribution line the person's own Claude Code settings add; `refuse`
means the project's messages name no tool, so leave it out. A Book before 1.7.36 has no such key, and its commit-msg
hook refuses the line: leave it out there, and say so once.

```
Add UserPreference feature with API and DB migration
Fix timezone default in UserPreference entity (D1)
Keep a deleted user's email reusable by ordering the lookup (D2)
```

## Step 4 — Commit

Write the message (the Write tool) to a file **outside the repository** — the session's
scratchpad, else the system temp folder — check it with the commit-msg hook's own script, and
commit from that file only when it passes. Spell the path out literally in both commands: the
guard reads the command's text, so a path held in a shell variable (`$MSG`) may be refused where
the same path written out passes, and a literal path always works:

```bash
python devtools/checks/check-commit-msg.py <msg-file>
git commit -F <msg-file>
```

Two commands, the second only when the first passes.

A refusal names the rule; fix the message and check again. No heredoc. If a **git hook** (`.githooks/pre-commit`) fails, fix what it names and
commit again — never `--no-verify`. A **guard** refusal is different: report it and stop
(CLAUDE.md — never route around it).

## Step 5 — Record the verdict

After the last commit, record the Step 1 review for it, so `book pr open` needs no
second review. A recipe's phase commit that skipped Step 1 skips this step: say so in the Result
(`Recorded: not recorded — recipe phase commit`); the recipe's own `/book:self-review` records it at its end.

```bash
python devtools/book.py reviewed READY --fingerprint <the review's Fingerprint: hash>
```

It records READY for the head commit only when the tree is clean and the committed
content is exactly what was reviewed — the same fingerprint. Anything else refuses
with its reason: something left uncommitted (a doc refresh moved to its own branch),
an edit or a new file after the review. A refusal is not a failure of the commit;
say what it said, and that `/book:self-review` must run on the head commit before
`pr open`. Never record without the fingerprint here.

## Result

```
Review: READY (<reused | ran>) · <fingerprint short>
Tests: tier <tier> (<reason>) — <executed / passed / skipped per suite> | none (checks)
Committed: <sha> <message>   (one line per commit)
Recorded: READY for <sha> | not recorded — <the tool's reason>
Left uncommitted: <paths> | none
```

---

## What next

- **Committed with READY recorded:** `/book:ship` — it runs the local CI on the head commit, drafts the
  description, and pushes and opens the pull request only when the person asks (CLAUDE.md, Git).
- **Stopped on a blocker:** fix it, then run `/book:commit` again; nothing was committed.
- **Not recorded:** the tool said why — commit what is left, or review again, then record.
- **In a flow** (`/book:flow`): `build-task` → `/book:ship`; `fix-defect` → `/book:ship`.
