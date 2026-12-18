---
name: peer-review
description: >
  In a Book repository, use when an open pull request (Bitbucket or GitHub) needs reviewing —
  "/book:peer-review", "review PR #NN" — with the findings posted to it as inline comments after confirmation.
  Checks conformance to the FSD and our docs, then correctness. Never approves, merges, declines or edits a
  PR, and never prints the API token. Before a PR exists, use book:self-review.
---

*`${CLAUDE_SKILL_DIR}` below is this skill's folder, the one that holds this `SKILL.md` (the base directory shown when the skill loads). If it reaches you unexpanded, write that folder's absolute path in its place; never run a command with the literal text.*

Review the current pull request and **post the findings to it**. `/book:self-review` is the same review before a PR
exists, printed to the terminal; this one requires an open PR and writes to it.

**Run it in a fresh session or a subagent, never in the session that wrote the change** (CLAUDE.md, Git).

| Argument | |
|---|---|
| *(none)* | Find the open PR whose source branch is the current branch |
| `pr=<id>` | Review that PR by number |
| `dry-run` | Do everything except post; print exactly what would be posted |

*The Book's command is `book`: `python devtools/book.py <command>` from the project's root.*
*No Book here?* A repository without `devtools/book.py` has no Book: say this skill works only in a repository with a Book (`/book:setup` installs one, if the person wants it), and do nothing else.

---

## Hard limits

1. **Never post without explicit confirmation.** Comments notify the whole reviewer list, are attributed to the
   token's owner, and cannot be tidied away on a 150-file diff. Show the findings and the posting plan, and wait for
   a yes. `dry-run` skips the question because it skips the posting.
2. **Never approve, merge, decline or edit the PR.** `POST .../approve`, `.../merge`, `.../decline` and any `PUT` to
   the PR are out of scope even if asked mid-run; merging is the reviewer's decision, not the tool's.
3. **Post new top-level comments only.** `book pr` has no reply, edit or delete. It can also **resolve** a thread
   (`pr resolve`), **open** a PR (`pr open`) and **rewrite its description** (`pr describe`): this skill calls none of
   them. Resolving is a person's step; opening and describing are `/book:ship`'s. **Fixing a posted finding is the
   person's step, in the Git host's page:** a cosmetic fix is edited in place; a change of substance is withdrawn and
   posted again as new. Replies are theirs.
4. **Never print, log or write the API token, even masked, nor ask for or accept one** (CLAUDE.md, *Private settings*).
5. **Do not post a finding you have not verified in the code.** A false positive on a PR is public and costs a
   reviewer more than a miss. A suspicion goes in the terminal review as a question, never onto the PR.
6. **Never edit the source under review.** A finding is something to report, not fix from here.

## Credentials

**This session never holds the token.** Every call to the Git host goes through `python devtools/book.py pr …`, which
reads your own stored credential inside its own process and sends it only to the host, never to the terminal, a file
or this transcript (the guard refuses any read of the credential store from a session). Writes go in **your** name; it
refuses a credential that is not a person's account.

| Need | Command |
|---|---|
| The PR for this branch, or `pr=<id>` | `book.py pr show` · `book.py pr show --number <id>` |
| Comments already on it (the dedupe key) | `book.py pr comments --number <id>`: top-level only, as `path:line` |
| Post the findings the person said yes to | `book.py pr post --number <id> --plan <file> --expect-head <head>`: `<file>` is a JSON list of `{"path", "line", "body"}` in plan order; `<head>` is the head recorded in Step 1. It refuses to post anything when the PR's head has moved |
| One more inline comment, later | `book.py pr comment --number <id> --path <file> --line <n> --body-file <file> --expect-head <head>` |
| **Never, from this skill** | `book.py pr resolve`, `book.py pr open`: hard limit 3 |

Findings go in a file in the scratchpad, never inline in the command. **If the tool reports no credential, say so and
stop** (hard limit 4).

---

## Process

### Step 1 — Resolve the PR

**The Git host first.** `git remote get-url origin`: **`book pr` works with Bitbucket and GitHub** (`bitbucket.org`,
`github.com`), whatever packs the Book installed. Any other host: stop before reading anything and say so in one line;
`/book:self-review` on the PR's branch gives the same review in the terminal.

`book.py pr show --number <id>` with `pr=<id>`; without it, `pr show` finds the open PR whose source branch is the
current branch (the repository comes from `origin`, never assumed). **No open PR: stop**, say which branch was
searched, and suggest `/book:self-review`; opening a PR is the author's decision. **More than one matches:** list
them and ask.

Record the PR's **source and destination branches** and its **head commit**. Inline line numbers refer to the file as
the PR stands, so a PR that moves under you invalidates them. `pr post` and `pr comment` pass the head as
`--expect-head`; if the tool says the head moved, stop, report what was posted, and review the new head.

### Step 2 — Establish context

- Read the PR title and description for the purpose; if thin, infer it from the code rather than asking.
- `git fetch origin`, so `origin/<source>` is the PR's head. **Read the PR's code, not the checkout's:** unless `git
  rev-parse HEAD` is the head commit, read files with `git show origin/<source>:<path>` and search with `git grep
  <pattern> origin/<source>`; Read and Grep see only the working tree.
- `python devtools/book.py review-scope --range origin/<destination>...origin/<source>`. **Read only the checklist
  files it prints:** the [method](references/review-method.md) and [Pass A](references/review-pass-a.md) always, and
  the Pass B dimensions the triage leaves applicable (all when a path is not placed). A `book:<skill>/<path>` file is
  in this plugin: read it at `${CLAUDE_SKILL_DIR}/../<skill>/<path>`; any other path is the project's. Place every
  path in the method's [scope-triage table](references/review-method.md#how-to-use-this-framework).
- Read the plan section in `docs/plans/` for each affected feature and the part of `docs/architecture.md` the triage
  points at, not the whole guide; make these reads together.
- Find the nearest comparable implementation: this codebase has strong conventions, and the sibling feature is
  usually the standard the PR is held to.

### Step 3 — Review, in two passes

`git diff origin/<destination>...origin/<source> --stat`. **Pass A (requirements → code: what is missing?), then
Pass B (code → itself: what is wrong?).** Pass A runs first on every review, however small the diff, and is never
skipped; why the order, and why only Pass A finds an omission: [Pass A](references/review-pass-a.md).

- **Pass A — Conformance:** run [`references/review-pass-a.md`](references/review-pass-a.md) in full (checks 1–15).
  Its conformance table, passing rows included, goes in the terminal review.
- **Pass B — Correctness:** work through the dimension files `review-scope` printed. Evaluate every dimension the
  diff can plausibly touch, mark the rest N/A, and report only what has evidence ([Anti-noise
  rules](references/review-method.md#anti-noise-rules)); a dimension not loaded is still a row in the coverage table.

**Review every changed file**; the one-line change to a configuration file is exactly where an authorization default
flips. **Tag every finding New or Pre-existing** ([§4](references/review-method.md#how-to-use-this-framework)),
assign [severity](references/review-method.md#severity) (CRITICAL / HIGH / MEDIUM / LOW / INFO), and **verify each
finding before it counts** ([Before a finding is reported](references/review-method.md#before-a-finding-is-reported)):
this codebase records most deliberate oddities in *Known trade-offs* in the project's `docs/architecture.md`.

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

**Wait for a yes.** "Looks good" about the *review* is not consent to *post*; ask again if ambiguous.

**Every defect you know about appears in this plan, whatever its provenance**: one discussed with the user, raised in
an earlier run, or read in a plan still needs a severity, an anchor and a row ([what already counts as a
finding](references/review-method.md#before-either-pass--what-already-counts-as-a-finding)). **Never write "already
reported"; ask "reported to whom?"** The PR's author has read none of your conversation.

### Step 5 — Post

**Inline comments only; no summary comment.** The findings carry the review, and a summary restates on a thread what
the reader is about to read on the lines. The verdict, counts and conformance table go to the terminal.

- **Every finding needs a line**, on the **line in the new file**. A finding with no obvious location has an anchor not
  yet thought through: "this logic has no test" belongs on the logic; "nothing runs this seed script" on the script;
  "a required field is missing" on the command or DTO that should carry it. Pin it where the author would make the
  change. Only when none exists (deleted code, a finding spanning files) does it stay in the terminal, and the report
  says so.
- **One comment per finding**; resolving happens as a unit and batched ones disappear. **Two findings on one line:**
  merge them or move one, at plan time.
- **Nothing machine-readable in the body**: no hidden marker, tracking id or signature (`pr post` refuses an HTML
  comment, which Bitbucket shows as text and GitHub hides).

**Only after the yes (hard limit 1)**, write the plan's inline findings in plan order to a JSON file in the scratchpad
(`[{"path": "src/…/CreateUserCommand.cs", "line": 106, "body": "**🔴 CRITICAL — …**\n\n…"}, …]`, `path` as the diff
spells it) and post with one call:

```bash
python devtools/book.py pr post --number <id> --plan <file> --expect-head <head>
```

The tool refuses a malformed or duplicate plan before reaching the host, checks the head, skips what this account
already posted on that line (a re-run keeps the wording), posts in order, stops at the first failure without
re-sending it, reads the comments back, and prints `<n> posted, <n> skipped, <n> failed, <n> not attempted` with each
`#id`. On a failure, **stop and report** what it printed; do not post the rest by hand. Once the cause is fixed (or
the person says to go on), run the same command again: it resumes. What each host accepts and refuses:
[Bitbucket](references/bitbucket-api.md), [GitHub](references/github-api.md).

### Step 6 — Report

State plainly: the PR, comments posted, skipped as duplicates (`pr post`'s counts and ids), the verdict, the PR URL,
the [coverage summary](references/review-method.md#coverage-summary) and the conformance table. End with the method's
[verdict block](references/review-method.md#the-verdict-block--every-review-ends-with-it); its verdict rule is the one
READY rule. **Never claim to have posted something that failed**, and never report a verdict the findings do not support.

---

## Comment format and tone

Inline comments are read in a narrow column beside the code: short, carrying what the author needs to act; the
reasoning belongs in the terminal review. Elements and definitions: [Finding
format](references/review-method.md#finding-format). Cite the project's own rule where one applies.

```markdown
**🔴 CRITICAL — two commits outside a transaction — New**

The first `SaveChangesAsync` commits the `User` on its own; EF wraps each call in its own transaction. If token
issuance or the second save fails, the user is committed with no invitation.

**Fix:** wrap both in `IUnitOfWork.ExecuteInTransactionAsync` (the dotnet pack's `.claude/book/dotnet/src.md`).
```

The author is a colleague, and the comment outlives the conversation.

- Describe the defect, never the person: "This commits before the token is issued", not "you forgot".
- Say what is right as well as wrong where genuinely notable; skip generic praise. Do not inflate severity.
- Where the requirements or architecture are ambiguous, say so and ask; never invent a requirement to justify a finding.

**The point is the maximum number of real defects with the minimum number of false positives, not the maximum number
of comments.**

## What next

- **Posted:** the author answers each comment or fixes it; review again after their new commits. This skill never
  approves, merges or declines.
- **Not posted:** the findings stay in the terminal; the person decides what to send.
- **A confirmed defect in merged code:** `/book:raise defect` the day it is found (CLAUDE.md, Features).
- **In a flow** (`/book:flow`): `review-teammate-pr` → done.
