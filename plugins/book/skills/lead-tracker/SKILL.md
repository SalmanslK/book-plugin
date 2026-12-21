---
name: lead-tracker
description: >
  Use when a project lead wants their private tracker created, updated, cleaned or read — "update my tracker",
  "who owes us what", "what needs a Playwright check". Kept outside the repository. Not for the plans' task
  statuses (book:progress).
argument-hint: "[update | left | browser] [path to the tracker]"
allowed-tools: Read, Grep, Glob
---

# /book:lead-tracker — everything still open, by owner, in order

**One private Markdown file per project, for the person leading it:** every outstanding task, wait and decision,
under whoever holds it, in the order to do it. The repository owns the facts; each line here is a short label and
the id that proves it. Where the two disagree, the repository wins and the line is corrected.

*The Book's command is `book`: `python devtools/book.py <command>` from the project's root.*
*`<base_ref>` below is what `python devtools/book.py config base_ref` prints.*
*No Book here?* A repository without `devtools/book.py` has no Book to read: work from git, the pull requests and
what the person says, use the repository's default branch as `<base_ref>`, and mention once that `/book:setup` installs one.

## Find the file

1. The path given, or a folder for trackers the person has already named in this session. This skill reads no memory,
   chat history or other file to find one.
2. Else ask once for the folder, and look there for this project's existing tracker, whatever its name.
3. One exists: keep its path and name. None: create `<Project>-Tracker.md` there.
4. More than one for the project (a `.previous.md` copy does not count): say so, use the newest undated one, and leave the others for the person to delete.

**The file is never inside a repository, never staged, committed or pushed, and never dated in its name.** A path
inside a git work tree is refused: ask for another.

## Which run

| Asked | Run | Writes |
|---|---|---|
| "update", "clean up the tracker", after merges, or no tracker yet | **Update** | the tracker only |
| "what's left", "what do I do next", "who owes us what" | **Left** | nothing |
| "what needs Playwright", "browser checks" | **Browser** | nothing |

## Update

**1. Read the whole tracker, then the sources.** Fetch first (`git fetch origin`); if it fails, say the answer is as
old as the last fetch.

| Fact | Source |
|---|---|
| Tasks, their order and owners | `docs/project.md`'s *Open tasks* on `<base_ref>` (`git show <base_ref>:docs/project.md`), and each plan's Tasks |
| Defects, questions | `docs/defects.md`, `docs/open-questions.md` and their archives, on `<base_ref>` |
| Merged since the *As of* date | `git log --first-parent --since=<as-of date> <base_ref>`; not `task-evidence.py` alone, which counts only from the last change to `docs/project.md` |
| Open pull requests and branches | the host, read-only; `git branch -r --no-merged <base_ref>` |
| What each server runs | `python devtools/book.py deploy status`, where the deploy pack is installed: read-only, over SSH, DEV and QA only. Any other server, or no answer: **(confirm)** |
| Replies, promises, dates | the person; a message or connector they point to |

**2. Give every line one verdict**, and keep the evidence for the report:

| Verdict | When | Do |
|---|---|---|
| Open | its source still shows it open | keep; correct its text, owner and wait |
| Done | its source shows it finished: merged, closed, answered, deployed | delete |
| Obsolete | dropped, replaced, or the thing it waited for is gone | delete |
| Duplicate | the same work or ask is on another line | merge into one, under whoever acts next |
| Unconfirmed | no source settles it, such as a chat reply or a call | keep, ending **(confirm)** |

`Built` in a plan means merged. It does not mean deployed, adopted by the front end or tested by QA: where one of
those is still owed, replace the task with that line. Call a change to the repository in progress only where an unmerged
branch or an open pull request carries it; where the person says it has started and neither exists, add **(confirm)**.

**3. Add what is missing:** each open task, defect, question, pull request and ask that is not there.
A large plan not yet started is one line (the plan and its open task numbers), not one line a task.

**4. Split each owner's list in two, then order each part.** One test decides: does the line end in a change to the
repository (a commit, a pull request, a merge) or in a deployment, a server's settings included?

| | Goes in |
|---|---|
| Yes: code, tests, migrations, a defect's fix, a plan, guide or other document in the repository, opening, reviewing or merging a pull request, a deploy, a setting on a server | **Development** |
| No: a question to answer or chase, a decision or approval, a client or BA ask, a meeting, a message, an account or access to arrange | **Non-development** |

Work that needs both is two lines: the decision under Non-development, and the change under Development, waiting on it.
Order each part: first what unblocks other people or the next release, then what can start now by severity and date,
then what waits. A line never sits above one it depends on in its own part; across the two, its wait names the other
line. Name a line by its action or id, never its number: each part counts from 1. Follow a plan's own task order.

**5. Keep the old version, then write.** Another session or the person may have saved the file since step 1: read it again
just before writing, and where it changed, carry those edits into the new version. The file has no git history: first copy
it to `<its name>.previous.md` beside it, replacing the last such copy. Write it in the shape below, then read the file once more, line by line: every line is open, appears once, has
an owner, sits in the right part, and a wait names who or what it waits on. Compare with the tracker as it was: every line that is gone has a
verdict. Put back any that has none.

**6. Report:** removed (each with its evidence), added, changed, every **(confirm)** line as a question to the person,
then the first three things to do. When the plans' Tasks lag behind what merged, say so and offer `/book:progress`.

## The shape

```markdown
# <Project> — what is left

**As of <Ddd YYYY-MM-DD>.** Open items only. Facts: `<path to docs/project.md>`.

- **Dates:** <next release, go-live, or "not set">
- **DEV / QA / UAT / production:** <what each runs, and what it lacks>

## 1. <Lead>, in order
### Development
1. **<Action>** (<id>). *Waits on <who or what>.*
   - <a step, caution or condition that would be lost otherwise>

### Non-development
1. **<Action>** (<id>).

## 2. <Teammate>, in order
### Development
1. **<Action>** (<id>).

## 3. Waiting on others
**<Person> (<role>)**
1. <The ask> (<id>). Asked <date>; chased by <name>; blocks <line or id>.

## 4. Browser checks
1. **<Screen and what to confirm>** (<id>) on <environment>. *<Ready, or waits on what>.*

## 5. Parked
- <Item>: until <what brings it back>.
```

- **A line is one action, its id and its wait.** A sub-line holds only a step, caution, condition or date that someone
  needs to do the work. Background, history and reasons stay in the document the id leads to.
- **An ask is written once, under the person who must act,** naming who chases it.
- **A section or part with nothing in it is left out.** *Waiting on others*, *Browser checks* and *Parked* are not split.
- **A tracker from before the split** is sorted into the two parts at its next update: no line is lost or reworded for it.
- **How-to notes** (a server command, a runbook) move to the project's runbook or a file beside the tracker. Propose the
  move; keep the note until the person agrees.
- **Never in it:** passwords, tokens, connection strings, customer data.

## Left

Read the tracker and check its lines against the sources above; change nothing. Print the open lines by owner, Development
then Non-development, in order, leaving out any found done and saying which. Name what could not be checked. Offer **Update** when lines were stale.

## Browser

List what only a real browser can settle: a page's behaviour, a flow across screens, an upload or download, a layout, a
link in an email. For each: the screen, what to confirm, the environment, the account role it needs, and whether the
build it needs is deployed there. Leave out what an automated test on `<base_ref>` already proves, naming the test.
**List, never run:** the person decides what is run and where, and production is never offered. An update writes
these lines to section 4.

## Never

- Act on a line: no message, ticket, deploy, merge, pull request or branch deletion. Keeping the list is the whole job.
- Delete a line because it is old, or call one done without seeing its source.
- Change the repository's documents from here: `/book:progress` and `/book:raise` own those.
- Invent an owner, an id, a date or a reply.

## What next

- Task statuses behind what merged: **`/book:progress`**, then update again.
- A line that is really an unrecorded defect or question: **`/book:raise`**.
- A message chasing someone: **`/book:write-for <person>`**; the person sends it.
