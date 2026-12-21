"""
Promises a skill's own words make, held where the skills live: the boilerplate tested these against its
copies until v1.3.0 moved them here.
"""
from __future__ import annotations

import re
import unittest
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[1] / "plugins" / "book" / "skills"
REVIEW_CHECKLIST = ("review-method.md", "review-pass-a.md", "review-b-core.md")


class ReviewAndShipTests(unittest.TestCase):
    def test_peer_review_never_resolves_and_ship_resolves_only_with_the_flag(self):
        review = "\n".join(path.read_text(encoding="utf-8") for path in (SKILLS / "peer-review").rglob("*.md"))
        self.assertNotIn("--confirm-author-settled", review, "/book:peer-review never resolves a thread")
        self.assertIn("--expect-head", review, "/book:peer-review posts only onto the head it reviewed")
        posts = [line for line in review.splitlines() if "pr post " in line and "--plan" in line]
        self.assertTrue(posts, "/book:peer-review posts its findings with pr post")
        self.assertTrue(all("--expect-head" in line for line in posts), posts)
        ship = (SKILLS / "ship" / "SKILL.md").read_text(encoding="utf-8")
        resolves = [line for line in ship.splitlines() if "pr resolve" in line]
        self.assertTrue(resolves)
        self.assertTrue(all("--confirm-author-settled" in line for line in resolves), resolves)

    def test_the_core_review_checklist_is_where_review_scope_names_it(self):
        # A project's `book review-scope` prints `book:peer-review/references/<file>` for these.
        for name in REVIEW_CHECKLIST:
            self.assertTrue((SKILLS / "peer-review" / "references" / name).is_file(), name)
        method = (SKILLS / "peer-review" / "references" / "review-method.md").read_text(encoding="utf-8")
        self.assertIn("This is the one READY rule", method)


# The triage table's rows, in order. A project's factory.toml [[review_scope.rows]] carries the same names
# (the boilerplate pins this list too), so a row added or renamed here must be added there in step.
TRIAGE_ROWS = [
    "Product code under `src/`", "An endpoint, request/response DTO or permission", "A migration", "Tests only",
    "Docs only (`docs/`, other `*.md`)", "Tooling (`devtools/`, `.claude/`, `.githooks/`, CI)",
    "A `CLAUDE.md` (root or nested)", "`requirements/**`", "`database-scripts/`, `scripts/`",
    "Root build and deploy config \u2014 `Directory.Packages.props`, `compose*.yaml`, `Dockerfile`, "
    "`appsettings*.json`, `bitbucket-pipelines.yml`",
    "Generated files \u2014 `docs/api/api-contracts.md`, `docs/database-erd.md`, a migration's `.Designer.cs`, "
    "the model snapshot",
]
ROW = re.compile(r"^\| (\d+) \|", re.M)


class ReviewChecklistTests(unittest.TestCase):
    """The core checklist's safeguards the boilerplate held until v1.3.0 (C1, C6, the one READY rule)."""

    def files(self) -> dict[str, str]:
        folder = SKILLS / "peer-review" / "references"
        return {name: (folder / name).read_text(encoding="utf-8") for name in REVIEW_CHECKLIST}

    def test_the_triage_table_has_the_pinned_rows(self):
        method = self.files()["review-method.md"]
        table = method.split("| The diff touches |", 1)[1].split("\n\n", 1)[0]
        cells = [line.split("|")[1].strip() for line in table.splitlines()[2:] if line.startswith("|")]
        self.assertEqual(cells, TRIAGE_ROWS)

    def test_every_core_check_appears_exactly_once(self):
        files = self.files()
        rows = [int(n) for text in files.values() for n in ROW.findall(text)]
        self.assertEqual(sorted({n for n in rows if rows.count(n) > 1}), [], "a check in two places")
        headed = {int(n) for heading in re.findall(r"^### A\d · .*$", files["review-pass-a.md"], re.M)
                  if "\u2014" in heading for n in re.findall(r"\b(\d+)\b", heading.split("\u2014", 1)[1])}
        prose = headed - set(rows)
        self.assertEqual(prose, {1, 3, 4, 15}, "the Pass A checks with no table row")
        self.assertEqual(sorted(set(rows) | prose)[:15], list(range(1, 16)), "checks 1-15, Pass A")

    def test_the_method_owns_the_one_ready_rule(self):
        others = [name for name, text in self.files().items() if name != "review-method.md" and "NOT READY" in text]
        self.assertEqual(others, [], "the READY rule is stated once, in the method")


class UpgradeSkillTests(unittest.TestCase):
    """/book:upgrade drives the 1.5 -> 1.6 move: its words must match what that upgrade does and asks."""

    def text(self) -> str:
        # The 1.6 move lives in a reference the skill reads only for a Book older than 1.7.
        return ((SKILLS / "upgrade" / "SKILL.md").read_text(encoding="utf-8") + "\n"
                + (SKILLS / "upgrade" / "references" / "legacy-migrations.md").read_text(encoding="utf-8"))

    def test_it_does_not_say_apply_writes_only_template_files(self):
        self.assertNotIn("writes only `BEHIND` and `NEW`", self.text())
        for written in ("every `CLAUDE.md`", "`factory.toml`", "book-files.lock"):
            self.assertIn(written, self.text())

    def test_it_has_a_going_to_1_6_section_with_each_step_the_report_asks_for(self):
        text = self.text()
        self.assertIn("## Going to 1.6", text)
        section = text.split("## Going to 1.6", 1)[1].split("\n## ", 1)[0]
        for step in ("`SPLIT`", "`CONFIRM`", "drift_accepted", "`[book] declined`", "`CONFLICT`",
                     "python devtools/book.py defects classify", "python devtools/book.py requirements import",
                     "check-rules.py --write", "/book:check-sources", "enabled = false"):
            self.assertIn(step, section, step)

    def test_a_split_nested_claude_md_is_never_one_to_delete(self):
        text = self.text()
        self.assertIn("| `SPLIT` |", text)
        self.assertIn("never delete", text.split("| `SPLIT` |", 1)[1].splitlines()[0])
        self.assertIn("**never delete one**", text)

    def test_the_carry_over_steps_are_numbered_once_and_keep_pending_merge_for(self):
        steps = self.text().split("### 3. Apply, then carry over", 1)[1].split("###", 1)[0]
        numbers = [line.split(".", 1)[0] for line in steps.splitlines() if line[:1].isdigit()]
        self.assertEqual(numbers, [str(n) for n in range(1, len(numbers) + 1)])
        self.assertIn("keeping `[book]\n   pending_merge_for` as it is", steps)

    def test_it_shows_the_diffs_to_decide_on_and_offers_the_routine_ones(self):
        # Book 1.6.0's report keeps the BEHIND and NEW diffs in a file of their own (Book D79).
        text = self.text()
        self.assertIn("*Diffs to decide on*", text)
        self.assertIn("`--diffs <path>`", text)
        self.assertIn("| `RETIRED` |", text)


def skill(name: str) -> str:
    return (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")


def front(name: str) -> str:
    return skill(name).split("\n---", 1)[0]


class BaseBranchTests(unittest.TestCase):
    """The base branch is the project's `base_ref` (the Book's rules, Git), not a fixed `origin/dev`."""

    CORE = ("self-review", "commit", "ship", "progress", "impact", "fact-check", "check-guides", "check-sources")

    def test_the_core_skills_read_the_base_from_the_settings(self):
        for name in self.CORE:
            with self.subTest(name):
                text = skill(name)
                self.assertIn("python devtools/book.py config base_ref", text)
                self.assertEqual(text.count("origin/dev"), 0, "never a fixed origin/dev")
                self.assertIn("(`book init` set it from the base-branch answer)", text)

    def test_a_skill_naming_base_ref_carries_the_settings_line(self):
        for path in sorted(SKILLS.glob("*/SKILL.md")):
            text = path.read_text(encoding="utf-8")
            if "<base_ref>" in text:
                with self.subTest(path.parent.name):
                    self.assertIn("python devtools/book.py config base_ref", text)

    def test_a_skill_that_runs_the_book_names_the_command_and_python_not_python3(self):
        for path in sorted(SKILLS.glob("*/SKILL.md")):
            text = path.read_text(encoding="utf-8")
            with self.subTest(path.parent.name):
                self.assertNotIn("python3 devtools", text)
                if "python devtools/book.py" in text:
                    self.assertIn("*The Book's command is `book`: `python devtools/book.py <command>` from the "
                                  "project's root.*", text)

    def test_commit_and_ship_name_the_protected_branches_from_the_settings(self):
        for name in ("commit", "ship"):
            # A list prints only with --json: without it `book config` refuses a list or a table.
            self.assertIn("python devtools/book.py config --json protected_branches", skill(name), name)


class DefectLifecycleTests(unittest.TestCase):
    """A fixed defect is closed by /book:raise, before the review, and /book:progress adds its PR (0.8.0)."""

    def test_raise_closes_a_defect_by_moving_it_never_deleting_it(self):
        text = skill("raise")
        self.assertIn("close <D id>", front("raise"))
        section = text.split("## Close a fixed defect", 1)[1].split("\n## ", 1)[0]
        for promise in ("docs/archive/defects-closed.md", "**Re-verify, never close from a commit message.**",
                        "**before\n   `/book:self-review`**", "`Partial`", "**Never\ndelete a row, never reuse an id.**"):
            self.assertIn(promise, text if promise.startswith("**Never") else section, promise)

    def test_the_fix_defect_flow_closes_before_the_review(self):
        steps = (SKILLS / "flow" / "flows" / "fix-defect.md").read_text(encoding="utf-8").split("## Steps", 1)[1]
        self.assertLess(steps.index("`/book:raise close`"), steps.index("`/book:self-review`"))

    def test_progress_adds_the_pr_and_never_closes_a_defect_itself(self):
        text = skill("progress")
        self.assertIn("never close a defect here", text)
        self.assertIn("**`/book:raise close <id>`**", text)

    def test_progress_rechecks_every_open_task_not_only_the_new_merges(self):
        # A merge one run missed is in no later run's span: its task stayed open for good. The list is git's own:
        # `task-evidence.py --all` took over 90 seconds on both real projects, git log under two.
        text = " ".join(skill("progress").split())
        for promise in ("**Then recheck every task still open**", 'git log --first-parent --format="%h %as %s" <base_ref>',
                        "Open its diff before marking the row", "how many open tasks were rechecked",
                        "the work is outside this repository"):
            self.assertIn(promise, text, promise)

    def test_progress_says_when_its_fetch_failed(self):
        text = " ".join(skill("progress").split())
        self.assertIn("**If the fetch fails, say so and ask before going on**", text)
        self.assertIn("if the fetch fails, say the answer is as old as the last fetch", text)

    def test_a_batch_is_sorted_and_approved_before_anything_is_written(self):
        section = skill("raise").split("## A batch", 1)[1].split("\n## ", 1)[0]
        for promise in ("**The FSD stays the only source of a requirement**", "**Show the table and stop.**",
                        "one `next_id.py` run", "**Duplicate**", "**Elsewhere**"):
            self.assertIn(promise, section, promise)


class TrackerTests(unittest.TestCase):
    def test_progress_only_suggests_and_reads_the_tracker_read_only(self):
        section = skill("progress").split("### 5. The work tracker", 1)[1].split("\n### ", 1)[0]
        self.assertIn("Claude never creates, edits, moves or comments on a ticket", section)
        self.assertIn("python devtools/book.py jira <key>", section)
        self.assertNotRegex(section, r"book\.py jira \S+ (create|edit|transition|comment)")


class LeadTrackerTests(unittest.TestCase):
    """/book:lead-tracker keeps a private file outside the repository, and acts on nothing in it."""

    def setUp(self):
        self.text = " ".join(skill("lead-tracker").split())

    def test_the_file_stays_out_of_every_repository(self):
        self.assertIn("never inside a repository, never staged, committed or pushed", self.text)
        self.assertIn("A path inside a git work tree is refused", self.text)

    def test_a_line_goes_only_with_evidence_and_an_unsettled_one_stays(self):
        for promise in ("no source settles it, such as a chat reply or a call | keep, ending **(confirm)**",
                        "every line that is gone has a verdict", "call one done without seeing its source"):
            self.assertIn(promise, self.text, promise)

    def test_it_counts_merges_from_the_trackers_own_date_and_keeps_the_old_version(self):
        # task-evidence.py alone said "nothing merged" the day project.md changed, with a week of merges unread.
        self.assertIn("git log --first-parent --since=<as-of date> <base_ref>", self.text)
        self.assertIn("first copy it to `<its name>.previous.md`", self.text)
        # The first real run found the file saved by another session between its read and its write.
        self.assertIn("read it again just before writing, and where it changed, carry those edits", self.text)

    def test_work_is_in_progress_only_with_a_branch_or_pull_request(self):
        self.assertIn("in progress only where an unmerged branch or an open pull request carries it", self.text)

    def test_it_acts_on_nothing_and_reading_runs_write_nothing(self):
        self.assertIn("no message, ticket, deploy, merge, pull request or branch deletion", self.text)
        self.assertIn("**List, never run:**", self.text)
        self.assertEqual(len(re.findall(r"\*\*(?:Left|Browser)\*\* \| nothing \|", self.text)), 2)

    def test_each_owners_list_is_split_by_one_test(self):
        self.assertIn("does the line end in a change to the repository (a commit, a pull request, a merge) or in a "
                      "deployment, a server's settings included?", self.text)
        shape = skill("lead-tracker").split("## The shape", 1)[1].split("```")[1]
        lead = shape.split("## 1. <Lead>", 1)[1].split("\n## 2.", 1)[0]
        self.assertLess(lead.index("### Development"), lead.index("### Non-development"))
        self.assertIn("Work that needs both is two lines", self.text)
        # Both live trackers said "waits on 1", which means nothing once each part counts from 1.
        self.assertIn("Name a line by its action or id, never its number", self.text)
        self.assertIn("no line is lost or reworded for it", self.text)

    def test_it_works_without_a_book_and_offers_setup(self):
        self.assertIn("work from git, the pull requests and what the person says", self.text)
        self.assertIn("`/book:setup`", self.text)


class BeforeBuildTests(unittest.TestCase):
    def test_fact_check_lists_the_owed_tests_in_the_one_matrix(self):
        section = skill("fact-check").split("## Before build", 1)[1].split("\n## ", 1)[0]
        for promise in ("`MISSING`", "`planned:`", "`before build`", "The plan does not copy the rows"):
            self.assertIn(promise, section, promise)
        self.assertIn("before-build <module>", front("fact-check"))

    def test_new_feature_runs_it_after_the_api_outline(self):
        steps = (SKILLS / "flow" / "flows" / "new-feature.md").read_text(encoding="utf-8")
        self.assertLess(steps.index("`/book:outline-api`"), steps.index("`/book:fact-check before-build`"))
        self.assertLess(steps.index("`/book:fact-check before-build`"), steps.index("`/book:impact`"))


REGISTER_STATUSES = ("NOT_BUILT", "BUILT", "VERIFIED", "CONTRADICTED", "NOT_BACKEND", "DEFERRED", "REVERIFY")


class RegisterTests(unittest.TestCase):
    """From Book 1.6 the requirements register (docs/requirements/) is the record; the old matrix is a stub."""

    def test_every_file_that_names_the_old_matrix_also_names_the_register(self):
        stale = [path.relative_to(SKILLS).as_posix() for path in sorted(SKILLS.rglob("*.md"))
                 if "spec-traceability" in (text := path.read_text(encoding="utf-8")) and "docs/requirements" not in text]
        self.assertEqual(stale, [], "a 1.6 Book keeps its rows in docs/requirements/<module>.md")

    def test_fact_check_writes_the_register_with_its_own_statuses(self):
        text = skill("fact-check")
        section = text.split("## Which record", 1)[1].split("\n## ", 1)[0]
        self.assertIn("**never write rows to it**", section)
        self.assertIn("`docs/requirements/<module>.md`", section)
        for status in REGISTER_STATUSES:
            self.assertIn(f"`{status}`", text, status)
        self.assertIn("`NOT_BUILT` in the register", text.split("## Before build", 1)[1])

    def test_sync_sources_marks_a_changed_requirement_reverify(self):
        self.assertIn("becomes `REVERIFY` until `/book:fact-check`", skill("sync-sources"))

    def test_impact_does_not_trust_a_block_read_from_the_retired_matrix(self):
        text = skill("impact")
        # The Grep tool, which every skill may use: `git grep` would ask, and its `-O` runs a program (Book D113).
        self.assertIn("with the Grep tool, case-insensitive, for `<section name>` in `docs/requirements/`",
                      " ".join(text.split()))


class BaselineTests(unittest.TestCase):
    """/book:baseline fills gaps and never overwrites: the promises its text makes (Book v1.8)."""

    def test_it_keeps_a_document_that_has_content_and_writes_nothing_unapproved(self):
        text = skill("baseline")
        for promise in ("never overwrites", "**It fills gaps and stops there:**", "Show **every draft and stop.**",
                        "write only what is approved", "overwrite or reword a document that has content"):
            self.assertIn(promise.lower(), text.lower(), promise)

    def test_it_reads_the_fsd_before_the_code_and_marks_what_it_infers(self):
        text = skill("baseline")
        self.assertLess(text.index("the FSD (highest"), text.index("then **the code**"))
        self.assertIn("[INFERRED]", text)

    def test_it_never_marks_a_task_built_or_settles_a_disagreement(self):
        text = skill("baseline")
        self.assertIn("mark a task `Built`", text)
        self.assertIn("`/book:progress`", text)
        self.assertIn("settle a disagreement", text)

    def test_it_says_there_is_nothing_to_baseline_for_a_project_the_book_carried(self):
        self.assertIn("nothing to baseline", skill("baseline"))

    def test_it_imports_plans_from_another_folder_by_copying(self):
        text = skill("baseline")
        self.assertIn("docs/superpowers/plans/", text)
        self.assertIn("**copied**", text)

    def test_it_is_read_only_until_a_person_approves(self):
        self.assertIn("allowed-tools: Read, Grep, Glob", skill("baseline"))


class CheckSourcesTrimTests(unittest.TestCase):
    """The capture mechanics load only when a source moved, and the skill keeps the rules that bind every run."""

    REFERENCE = SKILLS / "check-sources" / "references" / "capturing-and-deltas.md"

    def test_the_skill_points_at_the_reference_and_keeps_the_cadence_rule(self):
        text = skill("check-sources")
        self.assertIn("references/capturing-and-deltas.md", text)
        self.assertIn("**At most one capture per source per week**", text)
        self.assertIn("`applies delta <stamp>`", text)
        self.assertNotIn("### Between captures — a delta", text, "the mechanics live in the reference, once")

    def test_the_reference_holds_the_mechanics(self):
        text = self.REFERENCE.read_text(encoding="utf-8")
        for needed in ("### Between captures — a delta", "### Capturing", "### After a capture — reconcile",
                       "devtools/book.py requirements delta", "devtools/book.py requirements reconcile", "capture_day", "backup/"):
            self.assertIn(needed, text, needed)

    def test_the_rules_every_run_needs_stay_in_the_skill(self):
        text = skill("check-sources")
        for rule in ("## Blocked means stop", "**Never edit anything in `requirements/`.**", "## Rules", "## Report"):
            self.assertIn(rule, text, rule)


class ProsePassTests(unittest.TestCase):
    """check-consistency's opt-in wording pass never rewrites meaning (Book v1.8)."""

    def test_it_is_opt_in_and_after_the_audit(self):
        text = skill("check-consistency")
        self.assertIn("### Phase 8 — Prose (only when asked: `/book:check-consistency prose`)", text)
        self.assertIn("never part of a default Audit", text)
        self.assertLess(text.index("### Phase 7"), text.index("### Phase 8"))

    def test_it_skips_what_is_verbatim_and_never_rewrites_a_rule(self):
        text = skill("check-consistency")
        for promise in ("Skip** fenced code", "quoted FSD or client text (verbatim, errors included)",
                        "Never reword a rule, a requirement or a decision"):
            self.assertIn(promise, text, promise)
        self.assertIn("allowed-tools: Read, Grep, Glob", text)


class ReviewStartsNoTestsTests(unittest.TestCase):
    def test_self_review_starts_no_test_run_and_stops_any_it_started(self):
        # Plugin 1.0.30 (Book D210): a review that ran the self-tests in the background left them running.
        text = skill("self-review")
        self.assertIn("starts no test run, build or `ci-local.sh`, in the foreground or the background", text)
        self.assertIn("is stopped before the verdict", text)


class GitHostTests(unittest.TestCase):
    def test_the_skills_that_use_book_pr_check_the_host_first(self):
        for name in ("ship", "peer-review"):
            self.assertIn("**`book pr` works with Bitbucket and GitHub**", skill(name), name)


NO_BOOK = ("*No Book here?* A repository without `devtools/book.py` has no Book: say this skill works only in a "
           "repository with a Book (`/book:setup` installs one, if the person wants it), and do nothing else.")
RELEASE = re.compile(r"\*\*The Book release this plugin installs:\*\* `(v\d+\.\d+\.\d+)`, from "
                     r"`https://github\.com/SalmanslK/book-boilerplate`")


class AnyRepositoryTests(unittest.TestCase):
    """From 0.9.0 the plugin works on any codebase: /book:setup installs the Book, the rest offer it."""

    def test_every_skill_and_agent_but_flow_and_setup_offers_setup_where_there_is_no_book(self):
        # write-for drafts from what the person gives where there is no Book, its facts marked unconfirmed;
        # lead-tracker works from git and the pull requests.
        files = [p for p in sorted(SKILLS.glob("*/SKILL.md"))
                 if p.parent.name not in ("flow", "setup", "write-for", "lead-tracker")]
        missing = [p.relative_to(SKILLS.parent).as_posix() for p in files
                   if NO_BOOK not in p.read_text(encoding="utf-8")]
        # An agent cannot offer anything to the person: it tells its caller, which offers /book:setup.
        missing += [p.relative_to(SKILLS.parent).as_posix() for p in sorted((SKILLS.parent / "agents").glob("*.md"))
                    if "has no Book yet: report exactly that to the agent that called you"
                    not in " ".join(p.read_text(encoding="utf-8").split())]
        self.assertEqual(missing, [])

    def test_write_for_drafts_without_a_book_and_marks_the_facts_unconfirmed(self):
        text = " ".join((SKILLS / "write-for" / "SKILL.md").read_text(encoding="utf-8").split())
        self.assertIn("mark every fact in the draft as unconfirmed", text)
        self.assertIn("`/book:setup`", text)

    def test_setup_fetches_exactly_the_release_it_names_after_a_yes_and_removes_it(self):
        text = skill("setup")
        named = RELEASE.search(text)
        self.assertIsNotNone(named, "setup names the one Book release it installs")
        tag = named.group(1)
        commit = re.search(r"at commit `([0-9a-f]{40})`", text).group(1)
        readme = (SKILLS.parent / "README.md").read_text(encoding="utf-8")
        self.assertIn("README.md#get-the-book-release", text)
        self.assertIn("README.md#get-the-book-release", skill("upgrade"))
        self.assertEqual(sorted(set(re.findall(r"fetch --quiet --depth 1 \S+ ([0-9a-f]{40})", readme))), [commit],
                         "the download names that one commit, not a tag")
        self.assertNotIn("--branch", text, "no tag or branch is followed")
        self.assertIn("wait for the person's yes", text)
        self.assertIn("delete `<folder>`", text)
        self.assertIn("--target .", text)

    def test_the_readme_names_the_release_setup_installs(self):
        tag = RELEASE.search(skill("setup")).group(1)
        readme = (SKILLS.parents[2] / "README.md").read_text(encoding="utf-8")
        self.assertIn(f"installs the Book release it names ({tag})", readme)


class CommandNameTests(unittest.TestCase):
    def test_no_skill_or_agent_runs_the_command_by_its_old_name(self):
        # From 0.6.0 every Book that pins the plugin is on template 1.5.0, where factory.py is no command:
        # no file runs it, under any path, with a command after it.
        plugin = SKILLS.parent
        named = [path.relative_to(plugin).as_posix() for path in sorted(plugin.rglob("*"))
                 if path.is_file() and re.search(r"factory\.py\s+[\w-]",
                                                 path.read_text(encoding="utf-8", errors="replace"))]
        self.assertEqual(named, [])


class PathTests(unittest.TestCase):
    """A skill runs from the plugin's folder: its links to the project cannot resolve, and a path it names
    through ${CLAUDE_SKILL_DIR} must say how to resolve it when the variable is not expanded."""

    def test_every_skill_that_uses_the_skill_dir_says_how_to_resolve_it(self):
        missing = [path.parent.name for path in sorted(SKILLS.glob("*/SKILL.md"))
                   if "${CLAUDE_SKILL_DIR}/" in (text := path.read_text(encoding="utf-8"))
                   or "${CLAUDE_SKILL_DIR}\\" in text
                   if "If it reaches you unexpanded" not in text]
        self.assertEqual(missing, [])

    def test_no_markdown_link_points_into_the_project(self):
        link = re.compile(r"\]\(((?:CLAUDE|AI-DEVELOPMENT-GUIDE|README)\.md|(?:docs|devtools|requirements|src|tests)/)[^)]*\)")
        found = [f"{path.relative_to(SKILLS).as_posix()}: {match.group(0)}" for path in sorted(SKILLS.rglob("*.md"))
                 for match in link.finditer(path.read_text(encoding="utf-8"))
                 if not (path.parent / match.group(0)[2:-1].split("#")[0]).exists()]
        self.assertEqual(found, [], "write a project path as text: the project's `CLAUDE.md`, section ...")

    def test_the_review_checks_are_counted_alike(self):
        texts = "\n".join(path.read_text(encoding="utf-8") for path in
                          [SKILLS / "self-review" / "SKILL.md", *(SKILLS / "peer-review" / "references").glob("*.md")])
        self.assertNotIn("160 checks", texts)
        self.assertNotIn("checks 16–160)", texts)
        self.assertIn("161 named checks", texts)


class SyncThreadsTests(unittest.TestCase):
    """/book:sync-threads (1.0.6) changes nothing on the FSD or in the question files before a yes."""

    def test_it_proposes_everything_and_stops_before_any_change(self):
        text = skill("sync-threads")
        for promise in ("nothing\nis posted, resolved, reopened or written before the person approves the exact plan",
                        "## 4. Show the plan and stop", "act only on what they approve",
                        "Reply exactly **Reminder**", "An assumption or a Recommendation is not an answer",
                        "`docs/archive/questions-resolved.md`", "`/book:raise`", "Never change the FSD's text"):
            self.assertIn(promise, text, promise)

    def test_its_plan_has_every_section(self):
        plan = skill("sync-threads").split("FSD threads — proposed changes", 1)[1].split("```", 1)[0]
        for section in ("Resolve:", "Reopen:", "Follow up:", "New comments:", "Questions:",
                        "Needs clarification:", "No action:"):
            self.assertIn(section, plan, section)

    def test_the_answers_arrived_flow_ends_with_the_threads(self):
        steps = (SKILLS / "flow" / "flows" / "answers-arrived.md").read_text(encoding="utf-8")
        self.assertLess(steps.index("`/book:sync-sources`"), steps.index("`/book:sync-threads`"))


class CredentialWordingTests(unittest.TestCase):
    """Plugin 1.0.7: the directory's validator read the words `git credential fill` in peer-review (a sentence
    saying the guard refuses it) as the skill reading the person's credential. No shipped file names it."""

    def test_no_shipped_file_names_the_credential_read_command(self):
        plugin = SKILLS.parent
        named = [str(path.relative_to(plugin)) for path in plugin.rglob("*.md")
                 if "credential fill" in path.read_text(encoding="utf-8")]
        self.assertEqual(named, [])

    def test_no_line_starts_with_a_password_manager_command(self):
        # Plugin 1.0.8: a wrapped line that began "pass brings it in line" read to the validator as the `pass`
        # password manager. A line in a shipped file never starts with one of these words.
        plugin = SKILLS.parent
        found = [f"{path.relative_to(plugin)}:{n}" for path in plugin.rglob("*.md")
                 for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1)
                 if re.match(r"\s*(pass|gopass|secret-tool|keyring)\b", line)]
        self.assertEqual(found, [])


if __name__ == "__main__":
    unittest.main()
