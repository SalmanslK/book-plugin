---
name: peer-review
description: >
  Use when an open pull request (Bitbucket or GitHub) needs reviewing — "/book:peer-review", "review PR #NN" — and
  the findings should be posted to it as inline comments after confirmation. Checks conformance to the
  FSD and our docs, then correctness. Never approves, merges, declines or edits a PR, and never prints
  the API token. Before a PR exists, use book:self-review.
---

*`${CLAUDE_SKILL_DIR}` below is this skill's folder, the one that holds this `SKILL.md` (the base directory shown when the skill loads). If it reaches you unexpanded, write that folder's absolute path in its place; never run a command with the literal text.*

Review the current pull request and **post the findings to it**.

> **`/book:self-review` and `/book:peer-review` are not the same thing.** `/book:self-review`
> reviews a branch locally before a PR exists and prints its verdict to the
> terminal. This one requires an open PR and writes to it. Use `/book:self-review`
> before opening; use this one after.

**Run it in a fresh session or a subagent, never in the session that wrote the change** (CLAUDE.md, Git).

**Arguments**

| | |
|---|---|
| *(none)* | Find the open PR whose source branch is the current branch |
| `pr=<id>` | Review that PR by number |
| `dry-run` | Do everything except post. Prints exactly what would be posted |

*The Book's command is `book`: `python devtools/book.py <command>` from the project's root.*
*No Book here?* A repository without `devtools/book.py` has no Book yet: say so, offer `/book:setup`, which installs one, and do nothing else.

---

## HARD LIMITS

**1. Never post without explicit confirmation.** Comments notify the whole
reviewer list, are attributed to the token's owner, and cannot be tidied away
cleanly on a 150-file diff. Present the findings, show the posting plan, and wait
for the user to say yes. `dry-run` is the only mode that skips the question,
because it skips the posting.

**2. Never approve, merge, decline, or edit the PR.** This skill posts comments
and nothing else. `POST .../approve`, `POST .../merge`, `POST .../decline` and any
`PUT` to the pull request are out of scope — refuse them even if asked mid-run,
and say that merging is the reviewer's decision, not the tool's.

**3. Post new top-level comments only.** `book pr` has no reply, edit or delete. It
can also **resolve** a comment (`pr resolve`), **open** a PR (`pr open`) and **rewrite its description**
(`pr describe`): this skill calls none of them — resolving a thread, anyone's, is a person's step, and
opening or describing a PR is `/book:ship`'s.

**Fixing a posted finding is the person's step, in the Git host's own page.** A cosmetic fix (a typo, a wrong
line) they edit in place; a change of substance is never an edit — they withdraw the finding and this
skill posts the corrected one as new. Replies are theirs to post.

**4. Never print, log or write the API token, even masked, nor ask for or accept one**
(CLAUDE.md, *Private settings*; [Credentials](#credentials)).

**5. Do not post a finding you have not verified in the code.** A false positive
on a PR costs a reviewer more than a missed finding, because it is public and
someone has to argue it down. If a concern survives only as a suspicion, put it in
the terminal review as a question, never onto the PR as a finding.

**6. Never edit the source under review.** This skill reviews and posts
comments — it never touches the code itself. A finding is something to
report, not something to fix from here.

---

## Credentials

**This session never holds the token.** Every call to the Git host goes through
`python devtools/book.py pr …`, which reads your own stored credential
inside its own process and sends it only to the Git host — never to the terminal, a
file or this transcript (CLAUDE.md, *Private settings*; the guard refuses any read of
the credential store from a session). Its writes go in **your** name, and it refuses a
credential that is not a person's account.

| Need | Command |
|---|---|
| The PR for this branch, or `pr=<id>` | `book.py pr show` · `book.py pr show --number <id>` |
| Comments already on it (the dedupe key) | `book.py pr comments --number <id>` — top-level only, as `path:line` |
| Post the findings the person said yes to | `book.py pr post --number <id> --plan <file> --expect-head <head>` — `<file>` is a JSON list of `{"path", "line", "body"}` in plan order; `<head>` is the head commit recorded in Step 1. The tool refuses to post anything when the PR's head has moved ([Step 5](#step-5--post)) |
| One more inline comment, later | `book.py pr comment --number <id> --path <file> --line <n> --body-file <file> --expect-head <head>` — the same head check, for one comment |
| **Never, from this skill** | `book.py pr resolve`, `book.py pr open` — HARD LIMIT 3. `pr resolve` refuses without the author's confirmation flag, which this skill never passes |

The findings go in a file in the scratchpad — never inline in the command, where
newlines and quotes break. **If the tool reports no credential, say so and stop**
(HARD LIMIT 4).

---

## Process

### Step 1 — Resolve the PR

**The Git host first.** `git remote get-url origin`: **`book pr` works with Bitbucket and GitHub** (`bitbucket.org`, `github.com`), whatever packs the Book installed. Any other host: stop before reading anything, and say so in one
line — this skill posts through `book pr`; `/book:self-review` on the PR's branch gives the same review
in the terminal.

`book.py pr show --number <id>` with `pr=<id>`; without it, `book.py pr show`
finds the open PR whose source branch is the current branch. The tool reads the
repository from `origin`, never assumes it.

**Stop if there is no open PR.** Do not create one — opening a PR is the author's
decision. Say which branch was searched, and suggest `/book:self-review` instead, which
needs no PR.

**Stop if more than one matches.** List them and ask which.

Record the PR's **source and destination branches**, and its **head commit**. The
head commit matters: line numbers in inline comments refer to the file as the PR
currently stands, so a PR that moves under you invalidates them. `pr post` (and any
`pr comment`) passes it as `--expect-head`, so a comment from this review is never placed on a newer
head: if the tool says the head moved, stop, report what was posted, and review the new head.

### Step 2 — Establish context

Before reading the diff:

- Read the PR title and description for the intended purpose.
- `git fetch origin` first, so `origin/<source>` is the PR's head.
- **Read the PR's code, not the checkout's.** Unless `git rev-parse HEAD` is the PR's head commit, read each
  file with `git show origin/<source>:<path>` and search with `git grep <pattern> origin/<source>`; the
  Read and Grep tools see only the working tree, which may be another branch or an older commit.
- `python devtools/book.py review-scope --range origin/<destination>...origin/<source>`.
  **Read only the review checklist files it prints** — the
  [method](references/review-method.md) and [Pass A](references/review-pass-a.md) always,
  and the Pass B dimensions the triage leaves applicable (all of them when a path is not
  placed). A `book:<skill>/<path>` file is in this plugin, read it at `${CLAUDE_SKILL_DIR}/../<skill>/<path>`; any other path is the project's, from its root. Place every path in the method's
  [scope-triage table](references/review-method.md#how-to-use-this-framework): it names the
  affected features, the dimensions to press and what to read.
- Read the plan section in `docs/plans/` for each affected feature, and the part
  of `docs/architecture.md` the triage points at
  — not the whole guide. These reads are independent: make them together.
- Find a comparable existing implementation to compare against — this codebase has
  strong conventions, and the nearest sibling feature is usually the standard the
  PR should be held to.

If the description is thin, infer the purpose from the code rather than asking.

### Step 3 — Review, in two passes

```bash
git diff origin/<destination>...origin/<source> --stat
```

**Two passes, in this order: Pass A (requirements → code: what is missing?), then Pass B
(code → itself: what is wrong?).** Why the order, and why only Pass A finds an omission:
[Pass A](references/review-pass-a.md). **Pass A runs first on every review, however small
the diff, and is never skipped.**

#### Pass A — Conformance

Run [`references/review-pass-a.md`](references/review-pass-a.md) in full (checks 1–15): A1
requirements → code, **what is absent is a finding**; A2 code → our docs, **the FSD wins**;
A3 the docs the change invalidated. Its conformance table, passing rows included, goes in
the terminal review.

#### Pass B — Correctness

Work through the Pass B dimension files `review-scope` printed — the coverage
framework, not a checklist to paste anywhere: evaluate every dimension the diff can
plausibly touch, mark the rest N/A, and report only what has evidence
([Anti-noise rules](references/review-method.md#anti-noise-rules)). A dimension not loaded is still a row in the
coverage table.

**Review every changed file.** Do not stop at the first finding, and do not review
only the largest diff — the one-line change to a configuration file is exactly
where an authorization default flips.

**Tag every finding New or Pre-existing** — whether the diff created the
defect or merely touches, extends, or newly exposes one that was already
there. See
[How to use this framework, §4](references/review-method.md#how-to-use-this-framework).

Severity is assigned per [Severity](references/review-method.md#severity) — CRITICAL / HIGH / MEDIUM / LOW / INFO.

**Verify each finding before it becomes a finding**, per
[Before a finding is reported](references/review-method.md#before-a-finding-is-reported) — this codebase records
most of its deliberate oddities in
*Known trade-offs* (the project's `docs/architecture.md`).

### Step 4 — Show the plan and ask

Print the full review to the terminal first, then the posting plan:

```
Posting plan — PR #NN (feature/x → <destination>), head a1b2c3d

  Inline (7):
    🔴 src/…/CreateUserCommand.cs:106   Emails never sent outside Development
    🔴 src/…/CreateUserCommand.cs:97    Two commits outside a transaction
    …
  Terminal only — no honest anchor (1): a finding spanning files
  Skipped as already posted (2)

Post these to PR #NN? Nothing is written until you say yes.
```

**Wait for a yes.** "Looks good" about the *review* is not consent to *post* — ask
again if it is ambiguous.

**Every defect you know about appears in this plan, whatever its provenance.** A
finding you discussed with the user, raised in an earlier run, or read in a plan
still needs a severity, an anchor and a row here — see
[what already counts as a finding](references/review-method.md#before-either-pass--what-already-counts-as-a-finding).
The plan is the only place a reader can see the complete set, so anything absent
from it is a defect nobody has been told about. **Never write "already reported" in
a review; ask "reported to whom?"** — the audience here is the PR's author, who has
read none of your conversation.

### Step 5 — Post

**Inline comments only. Do not post a summary comment.** The
findings carry the review, and a summary alongside them restates on a thread what
the reader is about to read on the lines themselves.

**So every finding needs a line.** A finding with no obvious location is not
exempt — it is a finding whose anchor has not been thought about hard enough, and
there is nearly always an honest one:

| Looks location-less | Actually belongs on |
|---|---|
| "this logic has no test" | the logic, not the missing test file |
| "nothing runs this seed script" | the script |
| "a specified requirement is missing" | the command or DTO that should carry it |

Pin it where the author would make the change. Only when that genuinely does not
exist does the finding stay in the terminal review — and then say so out loud in
the report, rather than letting it disappear.

**The verdict, the counts and the conformance table go to the terminal**, not to
the PR. They are how the reviewer judges the review; the PR gets the work.

**One comment per finding.** Do not batch several findings into one inline comment;
they get resolved as a unit and the unaddressed ones disappear.

**Put nothing machine-readable in the body** — no hidden marker, tracking id or tool signature
(`pr post` refuses an HTML comment, which Bitbucket would show as visible text and GitHub would hide).

Inline comments go on the **line in the new file**. If a finding is about deleted
code, or spans files, or genuinely has no honest anchor, it stays in the terminal
review — an inline comment pinned to an arbitrary line reads as a mistake.

**Two findings on one line is the case to handle at plan time, not post time.**
Either merge them into one comment or move one to the line it really belongs on.

**Only after the person's yes (HARD LIMIT 1)**, write the plan's inline findings, in the
plan's order, to a JSON file in the scratchpad — `[{"path": "src/…/CreateUserCommand.cs",
"line": 106, "body": "**🔴 CRITICAL — …**\n\n…"}, …]`, `path` as the diff spells it — and post
them with one call:

```bash
python devtools/book.py pr post --number <id> --plan <file> --expect-head <head>
```

The tool does the mechanics: it refuses a malformed or duplicate plan before reaching the Git host,
checks the head, skips what this account already posted on that line (so a re-run keeps the
wording), posts in order, stops at the first failure without re-sending it, reads the comments back,
and prints `<n> posted, <n> skipped, <n> failed, <n> not attempted` with each comment's `#id`.

On a failure, **stop and report** what it printed. Do not post the rest by hand. Once the
cause is fixed (or the person says to go on), run the same command again: it resumes, skipping
what is already there. What the API accepts and refuses is in
[`references/bitbucket-api.md`](references/bitbucket-api.md) and [`references/github-api.md`](references/github-api.md).

### Step 6 — Report

State plainly: the PR, how many comments were posted, how many were skipped as
duplicates — `pr post`'s counts, and the ids it printed — and the verdict. Include the
[coverage summary](references/review-method.md#coverage-summary) and the
conformance table. Give the PR URL. End with the method's
[verdict block](references/review-method.md#the-verdict-block--every-review-ends-with-it) — its verdict rule is the
one READY rule.

**Never claim to have posted something that failed**, and never report a verdict
in the report that differs from the one the findings support.

---

## Comment format

Inline comments are read in a narrow column beside the code. Keep them short —
the reasoning belongs in the terminal review, and the comment carries what the
author needs to act.

```markdown
**🔴 CRITICAL — two commits outside a transaction — New**

The first `SaveChangesAsync` commits the `User` on its own; EF wraps each call in
its own transaction. If token issuance or the second save fails, the user is
committed with no invitation — and, given the email guard above, no way to issue
one. The comment claiming both are committed together is the dangerous part.

**Fix:** wrap both in `IUnitOfWork.ExecuteInTransactionAsync` (the dotnet pack's `.claude/book/dotnet/src.md`: *"Two
saves that must succeed together…"*). The block is re-run safe as written.
```

The elements and their definitions: [Finding format](references/review-method.md#finding-format). Cite
the project's own rule where one applies. What goes to the terminal instead: Step 5 and Step 6.

---

## Tone

The author is a colleague, and the comment outlives the conversation.

- Describe the defect, never the person. "This commits before the token is issued",
  not "you forgot".
- Say what is right as well as what is wrong. A review of a sound PR that lists
  only faults misrepresents it — the terminal review should name what was done well
  where it is genuinely notable, and skip generic praise entirely.
- Do not inflate severity to be heard ([Severity](references/review-method.md#severity)).
- Where the requirements or the architecture are ambiguous, say so and ask. Do not
  invent a requirement to justify a finding.

**The point is the maximum number of real defects with the minimum number of false
positives — not the maximum number of comments.**

---

## What next

- **Posted:** the author answers each comment or fixes it; review again after their new commits.
  This skill never approves, merges or declines.
- **Not posted:** the findings stay in the terminal; the person decides what to send.
- **A confirmed defect in merged code:** `/book:raise defect` the day it is found (CLAUDE.md, Features).
- **In a flow** (`/book:flow`): `review-teammate-pr` → done.
