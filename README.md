# Book plugin

The Book's AI skills and agents, packaged as one Claude Code plugin named `book`. Its skills are called
with the plugin's name in front: `/book:self-review`, `/book:commit`, `/book:check-sources`.

## What is here, and what is not

- **Here:** the skills (`plugins/book/skills/`) and the reviewer and tester agents (`plugins/book/agents/`).
- **Not here, by design:** a project's docs, its `devtools/factory/factory.toml`, its checks and scripts,
  its git hooks and its guard. CI and the hooks must find those inside the repository, and the guard
  must protect everyone who opens it, whether or not they installed this plugin. They come from the
  Book boilerplate.

A skill reads a project's files by their path from the project's root (`CLAUDE.md`, `docs/project.md`),
and its own helper scripts through `${CLAUDE_SKILL_DIR}`.

## The skills

| Skill | What it does | Formerly |
|---|---|---|
| `/book:flow` | Lists the 18 ready-made recipes (which skills, in what order, where a person decides), or walks one | — (new in 0.3.0) |
| `/book:setup` | Sets up the Book in a repository, or checks it is ready | `/book-setup` |
| `/book:upgrade` | Moves a Book to a newer template release | `/book-upgrade` |
| `/book:check-sources` | Checks the client's documents are current | `/requirements-check` |
| `/book:sync-sources` | Carries a new requirements revision through the whole Book | `/requirements-sync` |
| `/book:plan` | Starts a feature's plan from the template | `/plan-feature` |
| `/book:outline-api` | Drafts the API a screen needs, before it is built | `/api-contract-draft` |
| `/book:impact` | Lists what a change reaches, and the tests to run | `/change-impact` |
| `/book:raise` | Writes one defect or question with the next free id, sorts a batch before writing what is approved, and closes a fixed defect | — |
| `/book:self-review` | Reviews a branch before its commit or pull request | `/review-branch` |
| `/book:peer-review` | Reviews an open pull request and posts the findings | `/review-pr` |
| `/book:commit` | Reviews, then commits in logical groups | — |
| `/book:ship` | Runs the local CI and opens the pull request when asked | — |
| `/book:fact-check` | Checks the code and the plans against the FSD; `before-build` lists the test each requirement owes | `/fsd-audit` |
| `/book:check-docs` | Checks the docs against the code, both ways | `/docs-vs-code` |
| `/book:check-permissions` | Checks who may do what: the FSD's role rules against authorization §2 and the code; reports gaps, writes nothing | — (new in 0.4.0) |
| `/book:update-docs` | Brings the docs in line with code known to be right | `/docs-update-from-code` |
| `/book:check-consistency` | Finds docs that disagree or repeat each other | `/docs-consistency` |
| `/book:trim` | Trims and restructures the docs without losing anything | `/docs-trim` |
| `/book:progress` | Brings the task lists, and fixed defects' PRs, up to date with what merged; suggests (read-only) what the work tracker lacks | `/project-progress` |
| `/book:write-for` | A short message for a named non-engineer | — |

The agents are `book:reviewer` (formerly `book-reviewer`) and `book:tester` (formerly `book-tester`).
From Book template v1.5.0 the old names do nothing: a project keeps no stub under them.

From 0.5.0 the packs' skills are here too, and apply only where the project's `[book] packs` (in
`devtools/factory/factory.toml`) installed the pack; elsewhere they say so and stop. Their project facts
stay in `factory.toml`: `[fe_guides]` (the Drive folder, the internal error codes, the owners) and
`[deploy]` (the host, the environments, the runbook).

| Skill | Pack | Was, in the project |
|---|---|---|
| `/book:check-guides` | fe-guides | `/check-guides` (`/fe-guides-check` before 1.3) |
| `/book:publish-guides` | fe-guides | `/publish-guides` (`/fe-guides-publish` before 1.3) |
| `/book:release-notes` | fe-guides | `/release-notes` |
| `/book:deploy` | deploy | `/deploy` (`/deploy-dev-qa` before 1.3) |

Book template v1.6.0 to v1.6.3 need this plugin at 0.7.0 or later (its `plugin_min`; v1.5.1 needs 0.6.1, v1.5.0
0.6.0). From 0.6.0 a skill runs only `python devtools/book.py`, the Book's command since template v1.4.0. From
0.7.0 the scripts read a Book's settings through its own loader (`devtools/factory/book_config.py`:
`factory.toml` over the Book's defaults, from template 1.6) and an older Book's `factory.toml` as before;
`/book:raise` writes a defect's Type and Source and a question's State where the ledgers have them, and
`/book:check-sources` proposes each question's State. From 0.8.0 the skills take the base branch from a Book's
`base_ref` and the protected branches from its settings, not a fixed `dev`; `/book:raise close` closes a fixed
defect before its review; `/book:fact-check before-build` writes the tests a module owes into the matrix before
its code; and `/book:progress` suggests tickets, never creating one. In a 1.6 Book `/book:fact-check` writes the requirements register (`docs/requirements/`), `/book:sync-sources` marks a changed requirement `REVERIFY`, and `/book:ship` and `/book:peer-review` check the Git host first, as `book pr` works with Bitbucket only. 0.8.1 changes no skill: the plugin's README says what it runs and sends, with example prompts, troubleshooting and support, and `PRIVACY.md` is its privacy policy, for Anthropic's plugin directory. From 0.9.0 the plugin works on any codebase: `/book:setup` fetches the Book release it names (v1.6.8) into a repository that has none, and every other skill, in a repository without a Book, offers `/book:setup` instead of failing.

## Use it

```
claude plugin marketplace add SalmanslK/book-plugin
claude plugin install book@book-plugins
```

A project names it in its shared `.claude/settings.json` (`extraKnownMarketplaces` and
`enabledPlugins`), so everyone who opens the project is offered it.

## Change it

Edit the skills here, bump `version` in `plugins/book/.claude-plugin/plugin.json`, and run these before
committing. Push this plugin's release tag (v0.9.0) before the boilerplate release whose settings pin it (v1.6.0).

```
python tests/run.py
claude plugin validate plugins/book
claude plugin validate .
```

`tests/run.py` runs the self-tests of the skills' helper scripts and then `tests/check_skills.py`, which
checks every skill and agent loads: frontmatter, names, a `## What next` section, each description at
most 1,024 characters and all of them together under 9,000. It needs Python 3.11 or later and git, and
nothing else. A helper script finds the project from the folder it is run in (its git top level) and
reads the ledgers with that project's own `devtools/checks/ledger_ids.py` (and `/book:check-guides`, the
owner rule with its `devtools/checks/check-fe-guides.py`); the tests use copies of them from the
boilerplate in `tests/fixtures/`.

## Licence

Licensed for use only: see [LICENSE](LICENSE). You may install and use it in the projects you
work on; you may not redistribute it, or present it as your own, without the author's written
permission. Copyright (c) 2026 Salman Khan.
