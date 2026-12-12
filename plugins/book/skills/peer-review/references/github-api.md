# GitHub — what the PR tool sends, and what GitHub does with it

Every call goes through `python devtools/book.py pr …` (`devtools/factory/github.py` does the HTTP), for a
repository whose `origin` is on `github.com` (or where Actions sets `GITHUB_REPOSITORY`). The commands, their
arguments and their rules are the same as on Bitbucket ([`bitbucket-api.md`](bitbucket-api.md)): the tool turns
GitHub's answers into the same shape, so a finding is anchored, posted and read back the same way. The token is read
inside that process and never reaches this session — see [Credentials](../SKILL.md#credentials). This file is
what is different on GitHub.

---

## Where a finding goes

GitHub keeps two kinds of comment on a pull request: **review comments**, pinned to a line of the diff, and
**general comments**, on the conversation. `pr comments` lists both (the general ones only as a count); `pr post`
and `pr comment --path --line` write review comments.

| Field | Means |
|---|---|
| `path` | Repository-relative, forward slashes, **as the diff spells it** |
| `line` | The line in the **new** version (`side: RIGHT`), on a line the diff shows — GitHub refuses a line outside the diff with `422` |
| `commit_id` | The PR's head, which the tool reads itself; `--expect-head` still stops a comment on a head the review did not read |

A **reply** is a review comment with `in_reply_to_id`; the tool drops replies from the list, as on Bitbucket. A
comment on code a later push removed is *outdated*: GitHub clears its `line`, and the tool reads its
`original_line`, so the same finding is still found when `pr post` runs again.

HTML comments are **hidden** on GitHub, not shown as text; `pr post` still refuses one, since nothing
machine-readable goes in a body on either host.

## Resolving a thread

GitHub's REST API has no way to resolve a review thread: the tool uses GraphQL. `pr resolve --comment-id <id>`
finds the thread holding that comment and resolves it, and does nothing to one that is resolved already. The same
rule holds as on Bitbucket: `pr resolve` refuses without the author's confirmation flag, which only `/book:ship`
passes, and `/book:peer-review` never resolves anything.

## What must never be called

These sit one word away, and no skill makes them:

```
PUT    /pulls/<n>/merge                      ← never
PUT    /pulls/<n>/reviews + event APPROVE    ← approving is a person's decision
PATCH  /pulls/<n> with state closed          ← never
PATCH  /pulls/comments/<id>                  ← edits a comment, possibly someone else's
DELETE /pulls/comments/<id>                  ← deletes one
```

## `ai-files` and `protection` on GitHub

`book ai-files` passes an owner's own PR when every commit on it is an owner's, and any other once an owner's latest
review is an approval made on the PR's **current head commit** (GitHub names the commit a review was made on, so no
clock is compared). The owners are named by GitHub's numeric account id, which `book pr whoami` prints. A commit whose
email is linked to no account is nobody's. `book protection` reads **classic branch protection**; a ruleset is not
read, so a branch that only a ruleset protects reads as unprotected, and the output says so. Either one that cannot
read reports *Could not check* and never passes. `book verify` also asks a person to confirm that the owners' review is
required in CODEOWNERS and the branch's protection rules.

---

## Failures worth recognising

| The tool reports | Almost always |
|---|---|
| no GitHub token | No GitHub credential stored for the person — they store one; never paste it here |
| not a person's account | The stored credential belongs to an app or a bot (Actions' own token is one), so a PR it opens would not be theirs |
| `401` | The credential is revoked or expired |
| `403` | It lacks write access to pull requests — reading worked, so this surfaces at the first post. Or GitHub's secondary rate limit: **stop**, do not retry in a loop |
| `404` on a PR that exists | The token cannot see the repository (a private repository, or a token scoped to others), or the number is wrong |
| `422` on an inline comment | `path` or `line` is not in the diff; or the head moved and the line no longer exists |
| a GraphQL error on `pr resolve` | The token cannot resolve threads on this repository, or the comment is a general one: no review thread holds it |
| "may have been made" | The POST timed out after sending. **Look before posting again** — it may have landed |

**On any failure, stop and report what had already been posted** — `pr post` stops by itself and prints it. Its skip
key makes a re-run resume rather than duplicate.
