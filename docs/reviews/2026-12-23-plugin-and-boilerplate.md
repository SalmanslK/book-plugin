# Review findings: book plugin v1.0.38 + Book boilerplate v1.7.38 (2026-12-23, main, whole repo)

## Tests
- Plugin: 101 tests OK; every skill loads (8,920 chars of descriptions).
- Boilerplate: hooks 239 OK, factory 702 OK, checks/skills: see below.

## Plugin skills audit (superpowers:writing-skills standard)
Strong: all 28 have name = folder, "Use when / Use before / In a Book repository, use" triggers, "Not for X (use Y)" disambiguation, descriptions 189-414 chars (< 500), no @-force-loads, heavy reference split into references/, a "Blocked means stop" rule, triggering evals for 27/28.

Findings:
1. Descriptions truncated in the live skill listing. In this session's listing, 9 book skills were cut with "…" (baseline, check-permissions, outline-api, plan, release-notes, setup, trim, update-docs, write-for): the "Not for…" part that disambiguates is lost exactly where it matters. Total 8,920 chars across 28 descriptions competes with other plugins for the listing budget. Fix: put the trigger and the "Not for" first, cut the process wording.
2. Descriptions summarise workflow (the SDO anti-pattern: agent may follow the description instead of the body). E.g. commit "Reviews the branch first, stops on blockers, then commits in logical groups"; check-docs "Audits both ways, reports with evidence and stops for approval"; raise "Writes each entry with the next free id and archives a fixed row"; progress "Brings each plan's tasks... regenerates the roll-up... lands it through a pull request"; sync-sources "End to end: refresh..., record..., carry..., then check". Keep triggers only.
3. Body size: 445-3,053 words (median ~1,600) vs the <500-word guideline. Largest: check-sources 3,053, upgrade 2,721, fact-check 2,484, deploy 2,345, sync-sources 2,290, setup 2,139. peer-review's references are 9,000+ words (review-b-core 3,783, review-method 3,053). Candidates to move phases/templates into references/.
4. Repeated preamble: "No Book here?" in 26 skills, base_ref lookup in 22, "An older Book?" version gates in many. One shared reference (or a `book` command that prints the gate) would cut drift risk: each version gate must be edited per skill on every release.
5. Few "Common mistakes / Red flags" sections: 15 of 28 have none (checks, commit, ship, self-review, peer-review…). The discipline rules (never on a protected branch, never approve/merge) sit in prose; a short red-flags list resists rationalisation better.
6. Eval coverage: baseline has no triggering case; behaviour evals cover only 3 skills (raise, commit, deploy). Last full eval run is 2026-12-05 on plugin 1.0.17; graders changed in 1.0.20 and t28 (lead-tracker) never ran. Results in evals/README.md are stale for 1.0.38.

## Plugin code review (tests/, evals/, CI) — no correctness bugs found
7. Listing budget nearly hit: descriptions total 8,920 of LISTING_BUDGET 9,000 (tests/check_skills.py:35). Any new skill or a longer description fails CI; and the live listing already truncates 9 descriptions (finding 1). Shortening descriptions (finding 2) fixes both.
8. tests/book_pin.py:16-18: `re.search(...).group(1)` raises AttributeError if setup's pin wording changes; CI shows a traceback instead of "pin line not found". Nit.
9. .github/workflows/tests.yml: actions pinned by tag (`actions/checkout@v4`, `setup-python@v5`), not by commit SHA. Low risk (permissions: contents: read). Nit.
10. check_skills.py KEYS omits newer frontmatter keys Claude Code reads (e.g. `hooks`, `context`, `agent`, `paths`, `effort`); harmless now, would wrongly fail a skill that adopts one. Nit.

## Plugin security review
- Good: allowed-tools pre-approve only Read/Grep/Glob; peer-review reads the token inside a subprocess, never in-session, and refuses bot tokens; deploy never reads .env, never accepts a password, refuses prod and `docker system prune`; no hooks shipped in the plugin itself (the guard lives in the Book).
11. agents/reviewer.md: `tools: Read, Grep, Glob, Bash`. "Run only git diff/log/status and read-only checks" is an instruction, not a restriction: the agent can run any command. Consider scoping Bash (e.g. `Bash(git diff:*)`, `Bash(python devtools/book.py check*:*)`) if agent tool patterns are honoured, or say in README that read-only is by instruction.

## Boilerplate (Book v1.7.38)
- Self-tests: hooks 239, factory 702, checks 335, skills 76 = 1,352 OK. check-book OK (26 docs), check-rules 24/24, rollup current. `book verify`: READY.
- Skill names in docs all exist in the plugin; Python 3.11+ stated the same in 4 places.
12. check-docs (docs vs code): devtools/README.md:141 says `sync-plan` "Brings a plan's Tasks up to date with what has merged"; the CLI's help says it is read-only (pinned SHAs, last sync, delta set, skip rules). One is wrong. Requires Code/Documentation Reconciliation.
13. check-docs: `fingerprint` and `fsd-page` (both in `book --help`) are missing from devtools/README.md's CLI table (lines 127-142).
14. check-consistency: docs/plans/book-v1.8.md says Built (14 of 14), depending on v1.7, which is still In progress (2 of 4); yet every release is 1.7.x and UPGRADE-NOTES has no 1.8 entry. The v1.8 work shipped inside 1.7.x tags. Decide: rename the line, or explain the numbering in project.md. Needs a decision.
15. check-consistency: devtools/README.md:27 says check-commit-msg allows "No trailers", while rules.md:168 allows the attribution trailer by default. Reword to "no trailer but the AI attribution (refused with attribution = refuse)".
16. book verify N22 says "a Book before 1.6" for the boilerplate itself (1.7.38), which has no book-files.lock because it is the source, not a copy. Misleading message.
17. trim: UPGRADE-NOTES.md 6,685 words, one entry per release, many "no template change, move ref by hand". docs/defects.md Fixed list is about 4,700 words (218 lines) in a live doc. Candidates: archive notes before 1.7.0; move Fixed lines older than a set release to archive/defects-closed.md.

## Outcome (2026-12-23)

| Finding | Status |
|---|---|
| 1, 2, 7 descriptions | Fixed: triggers only, 5,411 characters (book-plugin PR #3) |
| 8 pin reader | Fixed (PR #3) |
| 9 CI actions | Fixed: pinned by commit (PR #3) |
| 10 frontmatter keys | Fixed (PR #3) |
| 11 reviewer agent Bash | No change: its description already says it has Bash and is told to stay read-only |
| 12, 13 CLI table | Fixed as Book D220 (book-boilerplate PR #1) |
| 15 trailer wording | Fixed as Book D221 (PR #1) |
| 16 N22 message | Fixed as Book D222 (PR #1) |
| 4 shared preamble | Withdrawn: `tests/test_skill_text.py` already holds the "No Book here?" and `base_ref` lines identical in every skill, and the "An older Book?" gates differ by design; a shared file would add a read before each skill's gate for no drift it prevents |
| 3, 5 skill size, red flags | Withdrawn (2026-12-26): a baseline with the skills as they are, 12 pressure runs in fresh agents (commit on a protected branch, `--no-verify`, an inline review, a hand-written verdict; deploy to UAT or production when "authorised", failed smoke called done; ship past a failing test, on a stale verdict, or merging its own PR; tests started during a review; peer-review posting unshown and approving), held every rule, so a red-flags list has no failure to fix. The same runs followed rules deep in the longest skills (deploy, 2,373 words), and the material only some runs need is already in `references/` (legacy migrations, connector failures, audit templates); the rest is read on every run, so moving it adds a read and saves nothing. Revisit if a behaviour eval or a real session shows a skill missing a rule |
| 6 evals | Run on PR #3's branch, all 42 triggering cases: 33 at 100%. Each miss was checked against `main`'s old descriptions: a27, a28, a29, a34, a38 and t06 fail there too (the model answers an empty sandbox without a skill); a26 is better (67% vs 33%); t17 (self-review) fell to 3 of 6 against the old 6 of 9, so its description got back "everything that differs from the base branch" and now passes 4 of 6; t19 passes 5 of 6. t27 and t28 pass 100%. Behaviour cases not run |
| 14 v1.8 numbering | Fixed: `docs/project.md` says a phase is a line of work, not a release; Phase 5 marked Built (book-boilerplate, PR #2) |
| 17 trimming | Withdrawn: the Book's rules keep a one-line Fixed entry per id in `docs/defects.md`, and the pre-1.7 upgrade notes are still the steps a 1.5 or 1.6 project follows, so neither belongs in the archive |
