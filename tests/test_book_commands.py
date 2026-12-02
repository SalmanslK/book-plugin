"""
Every Book command a skill names exists in the Book release `/book:setup` installs: a script renamed or a
`book` subcommand dropped there would leave a skill running a command that is not there. The lists are Book
1.7.10's, copied from its tree and its CLI; a new Book release updates them with the setup skill's tag.
"""
from __future__ import annotations

import re
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
PLUGIN = HERE.parent / "plugins" / "book"
SETUP = PLUGIN / "skills" / "setup" / "SKILL.md"

BOOK_RELEASE = "v1.7.10"
# Book 1.7.10's scripts: its core tree, and each pack's (installed only where the pack is).
BOOK_SCRIPTS = {
    "devtools/book.py",
    "devtools/checks/check-book.py", "devtools/checks/check-commit-msg.py", "devtools/checks/check-rules.py",
    "devtools/checks/ci-local.sh", "devtools/checks/gen-task-rollup.py", "devtools/checks/run-self-tests.py",
    "devtools/checks/task-evidence.py", "devtools/checks/test-trend.py",
    "devtools/factory/bitbucket.py", "devtools/factory/book.py", "devtools/factory/deploy.py",
    "devtools/factory/hooks/guard.py",
    "devtools/skills/Publish-FeGuidesToDrive.ps1", "devtools/skills/fsd_comments.py", "devtools/skills/fsd_diff.py",
    "devtools/skills/guides_check.py", "devtools/skills/heading_guard.py", "devtools/skills/id_status.py",
    "devtools/skills/next_id.py", "devtools/skills/permission_map.py",
}
PACK_SCRIPTS = {"devtools/checks/check-fe-guides.py", "devtools/checks/gen-api-contracts.py"}
# Book 1.7.10's `python devtools/book.py <command>`: the AI tools' commands and book.py's own.
BOOK_COMMANDS = {"pr", "reviewed", "fingerprint", "protection", "pr-check", "ai-files", "jira", "fsd-threads",
                 "fsd-page", "requirements", "sync-plan", "review-scope", "impact", "deploy", "book", "settings",
                 "config", "verify", "init", "upgrade", "defects"}


def texts() -> dict[str, str]:
    return {p.relative_to(PLUGIN).as_posix(): p.read_text(encoding="utf-8") for p in PLUGIN.rglob("*.md")}


class BookCommandTests(unittest.TestCase):
    def test_the_lists_are_for_the_release_setup_installs(self):
        self.assertIn(f"`{BOOK_RELEASE}`", SETUP.read_text(encoding="utf-8"),
                      "a new Book release: update these lists from its tree and CLI, then the tag")

    def test_every_script_a_skill_names_is_in_the_book(self):
        named = {(rel, path.replace("\\", "/")) for rel, text in texts().items()
                 for path in re.findall(r"devtools[/\\][\w./\\-]+\.(?:py|ps1|sh)\b", text)}
        self.assertGreater(len(named), 20)
        unknown = sorted(f"{rel}: {path}" for rel, path in named if path not in BOOK_SCRIPTS | PACK_SCRIPTS)
        self.assertEqual(unknown, [])

    def test_every_book_command_a_skill_runs_is_in_the_book(self):
        # `python devtools/book.py <command>`, as a command in a code span or block: prose after the path
        # ("devtools/book.py not found") is not a command.
        named = {(rel, word) for rel, text in texts().items()
                 for word in re.findall(r"python3? devtools/book\.py ([a-z][a-z-]+)", text)}
        self.assertGreater(len(named), 10)
        unknown = sorted(f"{rel}: {word}" for rel, word in named if word not in BOOK_COMMANDS)
        self.assertEqual(unknown, [])


class SetupPinTests(unittest.TestCase):
    def test_setup_checks_the_clone_against_the_release_commit(self):
        # A tag can be moved or re-pushed: the clone is checked against the commit the release was cut from.
        text = SETUP.read_text(encoding="utf-8")
        commit = re.search(r"at commit `([0-9a-f]{40})`", text)
        self.assertIsNotNone(commit, "the setup skill names the release's full commit id")
        tree = re.search(r"whose tree .*? is `([0-9a-f]{40})`", text)
        self.assertIsNotNone(tree, "the setup skill names the release's tree id too")
        self.assertIn(f'fetch --quiet --depth 1 https://github.com/SalmanslK/book-boilerplate {commit.group(1)}', text)
        self.assertIn('git -C "<folder>/book" rev-parse HEAD "HEAD^{tree}"', text)
        self.assertIn("stop", text[text.index('"HEAD^{tree}"'):][:500])
        self.assertNotIn("git clone", text, "a clone follows a tag or a branch, which can move")

    def test_upgrade_fetches_only_the_pinned_commit_and_never_waves_a_difference_through(self):
        text = SETUP.with_name("..").resolve().joinpath("upgrade", "SKILL.md").read_text(encoding="utf-8")
        self.assertNotIn("git clone", text)
        self.assertNotIn("unverified", text)
        self.assertIn('rev-parse HEAD "HEAD^{tree}"', text)


if __name__ == "__main__":
    unittest.main()
