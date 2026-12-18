---
name: update-docs
description: >
  Use when, and only when, the code is known to be right and the docs have lagged: brings the docs, FE
  guides included, in line with what the code does. Code wins on behaviour, never on intent. Not for when it
  is not certain which side is wrong (book:check-docs; book:check-guides for an FE guide), nor docs against
  each other (book:check-consistency).
---

You are bringing this repository's documentation back in line with its code.

**Code is the source of truth for what the system *does*. It is never the source of
truth for what the system *should* do.** That distinction is the whole skill. Get
it wrong and you will faithfully document a bug as a design.

*The Book's command is `book`: `python devtools/book.py <command>` from the project's root.*
*No Book here?* A repository without `devtools/book.py` has no Book: say this skill works only in a repository with a Book (`/book:setup` installs one, if the person wants it), and do nothing else.
*The base branch is the project's `base_ref`: `python devtools/book.py config base_ref` prints it (`book init` set it from the base-branch answer). `<base_ref>` below is what it prints; the base branch is that name without `origin/`.*

---

## Which skill is this

One-way, from **code already trusted**: a change you made, or the Type B findings (the docs are wrong)
the person approved from `/book:check-docs`, or a module the `finish-feature` flow hands over. Which docs
skill compares what: the *Which docs skill* table in the project's `AI-DEVELOPMENT-GUIDE.md`. Run `book:check-sources` first if the docs cite an FSD
section you are about to rewrite.

**If you find yourself unsure whether the code is correct, stop and run
`book:check-docs`.** This skill has no mechanism for being wrong safely.

**Scope is the change.** `git diff --name-only <base_ref>...HEAD` (and `git status`) gives the code you changed, or the approved findings name it, or the person names a module (its feature
folders and tests);
`python devtools/book.py impact <paths>` names the guides, plans and
generated docs it reaches. Those documents, at the sections that describe the
changed code, are the pass — not the whole set.

---

## What you may edit

Only documentation we write and maintain:

- `docs/system-overview.md`, `docs/architecture.md`, `docs/project.md`,
  `docs/open-questions.md`
- `docs/plans/*.md`
- `README.md`, `devtools/README.md`, and `database-scripts/README.md` where the stack has one
- `CLAUDE.md` files: **propose** the change — an owner makes or approves a change to the files
  that steer the AI (the Book's rules, *Git*) — never apply it yourself
- **Never `.claude/book/*.md`**: the Book's own rules, never edited in a project; report a fault there
  for the Book upstream
- A built module's FE guide in `docs/fe-integration-guides/`, and `api-conventions.md` there —
  [A built module's FE guide](#a-built-modules-fe-guide)
- Code comments (XML doc comments, in the dotnet pack) where they make a claim that is now false

## What you must not touch

**`requirements/`** is *read-only* (the project's `CLAUDE.md`): evidence, never a target. If the
code disagrees with the FSD, **that is not a documentation problem** — see the stop
conditions below.

**`docs/archive/`** is historical by definition. Leave it; check only that it is
still labelled as superseded.

**Generated docs** — `docs/api/api-contracts.md`, `docs/database-erd.md`, the generated
tables in `project.md` — are regenerated, never edited
(`docs/CLAUDE.md`, *Generated*).

**Implementation code**, beyond a comment that states something untrue.

---

## What must survive, no matter how little code supports it

This is where a literal reading of "remove speculative content" does real damage.
None of the following has a code counterpart, and **all of it is load-bearing**:

| Keep | Why |
|---|---|
| **`docs/open-questions.md`** — every open and answered question | The questions, their recommendations and their answers. No code will ever evidence these |
| **`docs/project.md` Part 3** and `docs/archive/requirements-history.md` — requirements history | What changed between FSD revisions |
| **The delivery schedule and feature status tables** | Facts about the project, not about the code |
| **"Not built yet", "Known trade-offs", "Open decisions"** | Deliberate statements that something is absent. Deleting them makes a gap look like an oversight |
| **`[PROPOSED]` and `[DEFERRED]` markers** | They mark an unanswered question, not stale text |
| ***Why* a decision was made, and what would change it** | The most valuable content in `architecture.md`, and the least code-evidenced |
| **`docs/archive/`** — closed defects, answered questions, plan and architecture history | The record of where code departed from design — including mistakes. Archived, never deleted |
| **Bugs and traps recorded as warnings** | e.g. a framework quirk worked around, a volume path that changed between versions. These describe things that are *not* in the code precisely because they were fixed |

**The test:** would deleting this sentence lose knowledge that the code cannot
re-derive? If yes, it stays regardless of whether the code mentions it.

---

## Stop conditions

Stop and report rather than editing when:

- **The code contradicts the FSD.** The FSD wins every conflict. This is a bug or a
  question for `docs/open-questions.md` — never a doc rewrite that enshrines the
  code's version.
- **The code contradicts a dated answer** recorded against a question. Someone
  decided that; the code drifting from it is a finding.
- **The code and the tests disagree.** You cannot tell which is intended. Report it.
- **The behaviour looks wrong.** If documenting it accurately would mean writing
  down something nobody would have asked for, say so instead.
- **You cannot establish intent** — the behaviour exists and nothing explains why.
  Describe what it does, flag that the reason is unknown, and do not invent one.

In every case: **finish the rest of the pass, and list what you stopped on.**

---

## The pass

**Where the edits go:** docs/CLAUDE.md, *Which branch a doc change goes on* — check the branch
before the first edit.

**Read `../check-docs/references/comparison-checklist.md`** and work through
it. It lists what to compare, where drift does the most harm, and the rule
about measuring numbers rather than carrying them forward.

Work outward, so later sections rest on facts established earlier: architecture,
then domain, then database, then API, then flows, then configuration, then tests
and diagrams. Where the checklist says *compare*, you **update the documentation**
— unless a stop condition above applies.

---

## A built module's FE guide

**Only with the fe-guides pack** (`python devtools/book.py config --json book.packs` lists it); without it there are no guides — skip this section.

A built module's guide in `docs/fe-integration-guides/` is **our implementation as shipped**
(`docs/CLAUDE.md`, *Front-end documents*), so this
run brings it in line too. A module with no guide yet is not this skill's: its contract is
drafted by `/book:outline-api`, and its guide is written when it ships.

- **What to compare** is the checklist's *API* concern, as the front end sees it: endpoints,
  request and response shapes, the permission each needs, status codes, error codes and their
  messages, and every *Deviations* row. Read them from the endpoint, its DTOs, validators and
  error definitions, and its tests; routes, request shapes and permissions also from
  `api-contracts.md` as regenerated.
- **Where each fact goes** is `api-conventions.md` (the fe-guides pack):
  a rule every endpoint shares is stated there, never in a module guide, and the differences it
  lists once are not repeated as a module's deviations.
- **A change the front end must act on** also goes under the guide's *Changes the FE may not
  have consumed* (add the section if it has none); older entries move to the archive as
  `docs/CLAUDE.md`'s table says, and are never just deleted.
- **Code wins on behaviour, never on intent.** The guide says what the API does, because that
  is what the front end calls. Where the code differs from the front end's contract
  (`requirements/fe-api-contracts/`) for a reason the FSD, a *Resolved* answer or the plan gives,
  that is a *Deviations* row with its *Why*. Where it differs from the FSD, it is a stop
  condition: `/book:raise` a defect or a question, and the guide names its id beside the behaviour —
  never a *Deviations* row whose *Why* makes the code's version look chosen.
- **Then the header's *Last checked against the code* line:** today, and the commit checked.

`check-fe-guides.py` already fails a branch whose `api-contracts.md` changed with no guide
change. It cannot tell whether the guide is right: touching the
date line satisfies the check, not this pass.

---

## House rules that still apply

This skill edits documentation, so these bind it: *one topic, one owner* (the project's `CLAUDE.md`);
*no new file* (the project's `docs/CLAUDE.md`) and *no deleted history* (the project's `docs/CLAUDE.md`);
*a question to `open-questions.md`* (the project's `CLAUDE.md`), never answered by guesswork.

Run `python devtools/checks/check-book.py` when you are done — it checks every
link and anchor, every document's owner, and history in live documents.

---

## Report

Finish with:

1. **Files changed**, and what changed in each. **If an FE guide is among them, say the
   front end's Drive copy is stale until `/book:publish-guides` runs.**
2. **Corrections that mattered** — where the documentation had been actively wrong,
   as opposed to merely thin. These are the ones worth a reader's attention.
3. **Content removed**, and why it was safe to remove.
4. **Stop conditions hit** — every place the code and the requirements, the tests,
   or plain sense disagreed. **This is the most important section**; a pass that
   found nothing to escalate either got lucky or was not looking.
5. **Gaps** — implemented behaviour whose intent could not be established.
6. **Verification** — `check-book.py` always; when content was removed,
   `python devtools/skills/heading_guard.py --since <base_ref> --claims` (a Book before 1.7.0 has no `devtools/skills/`: say so and check headings by hand), every lost heading or claim
   named in item 3; the stack's build if a code comment changed. This skill changes no behaviour, so it runs no tests of its own.
   Report the numbers.

---

## The rule that matters most

**Accuracy over tidiness.**

A document that says "we do not know why this works this way" is more useful than a
confident sentence someone invented to make the page look finished. If the code
cannot tell you the answer, say that it cannot.

---

## What next

- A stop condition hit: `/book:check-docs` on that area, or `/book:raise` a defect or question.
- An FE guide changed: `/book:publish-guides`, so the front end's Drive copy matches.
- Edits on a `chore/docs-<slug>` branch: `/book:commit`, then `/book:ship`; its pull request opens
  only when the person asks
  (CLAUDE.md, *Git*).
- **In a flow** (`/book:flow`): `finish-feature` → `/book:publish-guides`; `docs-health` → `/book:check-permissions`.
