"""
Every Book command a skill names exists in the Book release `/book:setup` installs: a script renamed or a
`book` subcommand dropped there would leave a skill running a command that is not there. The lists are Book
1.7.18's, copied from its tree and its CLI; a new Book release updates them with the setup skill's tag.
"""
from __future__ import annotations

import io
import json
import os
import re
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PLUGIN = ROOT / "plugins" / "book"
sys.path.insert(0, str(HERE))
import book_pin  # noqa: E402
SETUP = PLUGIN / "skills" / "setup" / "SKILL.md"

BOOK_RELEASE = "v1.7.40"
# Book 1.7.18's scripts: its core tree, and each pack's (installed only where the pack is).
BOOK_SCRIPTS = {
    "devtools/book.py",
    "devtools/checks/check-book.py", "devtools/checks/check-commit-msg.py", "devtools/checks/check-rules.py",
    "devtools/checks/ci-local.sh", "devtools/checks/gen-task-rollup.py", "devtools/checks/run-self-tests.py",
    "devtools/checks/task-evidence.py", "devtools/checks/test-trend.py",
    "devtools/checks/check-requirements.py", "devtools/checks/project-steps.sh",
    "devtools/factory/bitbucket.py", "devtools/factory/book.py", "devtools/factory/deploy.py", "devtools/factory/github.py",
    "devtools/factory/hooks/guard.py", "devtools/factory/hooks/session_status.py",
    "devtools/skills/Publish-FeGuidesToDrive.ps1", "devtools/skills/close_defect.py", "devtools/skills/fsd_comments.py", "devtools/skills/fsd_diff.py",
    "devtools/skills/guides_check.py", "devtools/skills/heading_guard.py", "devtools/skills/id_status.py",
    "devtools/skills/next_id.py", "devtools/skills/permission_map.py",
}
PACK_SCRIPTS = {"devtools/checks/check-fe-guides.py", "devtools/checks/gen-api-contracts.py"}
# Book 1.7.18's `python devtools/book.py <command>`: the AI tools' commands and book.py's own.
BOOK_COMMANDS = {"pr", "reviewed", "fingerprint", "protection", "pr-check", "ai-files", "jira", "fsd-threads",
                 "fsd-page", "requirements", "sync-plan", "review-scope", "impact", "deploy", "book", "settings",
                 "config", "verify", "init", "upgrade", "defects", "plan-check"}


# The book plugin release Book 1.7.18's .claude/settings.json pins: a plugin release that installs a Book pinning an
# older one hands every new project the older skills at its next session.
BOOK_PINS_PLUGIN = "v1.0.40"
PLUGIN_JSON = PLUGIN / ".claude-plugin" / "plugin.json"


def book_checkout() -> Path | None:
    """A local clone of the Book boilerplate (BOOK_CHECKOUT, else the sibling folder), to read the release from."""
    for candidate in (os.environ.get("BOOK_CHECKOUT"), str(HERE.parents[1] / "book-boilerplate")):
        if candidate and (Path(candidate) / ".git").exists():
            return Path(candidate)
    return None


# devtools/book.py runs these as `book <step>`: their flags are the `book` subcommand's.
BOOK_STEPS = ("verify", "init", "upgrade", "defects")

# Run in a separate interpreter on the release's own files: each subcommand's flags, and the choices of its
# positional arguments (`pr`'s actions, `reviewed`'s verdicts).
CLI_DUMP = """
import argparse, json, sys
sys.path.insert(0, sys.argv[1])
import factory
top = factory.parser()
out = {}
for action in top._actions:
    if isinstance(action, argparse._SubParsersAction):
        for name, sub in action.choices.items():
            out[name] = {
                "flags": sorted({o for a in sub._actions for o in a.option_strings}),
                "choices": sorted({str(c) for a in sub._actions if not a.option_strings and a.choices
                                   for c in a.choices}),
            }
print(json.dumps(out))
"""


def release_cli(checkout: Path, commit: str) -> dict[str, dict[str, list[str]]]:
    """Each `book` subcommand's flags and choices, from the release commit's parser (not the working tree's)."""
    archive = subprocess.run(["git", "-C", str(checkout), "archive", "--format=tar", commit, "devtools"],
                             capture_output=True, check=True).stdout
    with tempfile.TemporaryDirectory() as folder:
        with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
            tar.extractall(folder, filter="data") if hasattr(tarfile, "data_filter") else tar.extractall(folder)
        factory = Path(folder) / "devtools" / "factory"
        out = subprocess.run([sys.executable, "-I", "-c", CLI_DUMP, str(factory)], cwd=folder,
                             capture_output=True, text=True, encoding="utf-8", check=True).stdout
    return json.loads(out)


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


class ReleasePairTests(unittest.TestCase):
    def test_the_book_setup_installs_pins_this_plugin_release(self):
        version = json.loads(PLUGIN_JSON.read_text(encoding="utf-8"))["version"]
        self.assertEqual(BOOK_PINS_PLUGIN, f"v{version}",
                         "release a Book that pins this plugin, then point the setup skill at it")

    def test_the_lists_match_the_release_where_a_book_checkout_is_at_hand(self):
        checkout = book_checkout()
        commit = re.search(r"at commit `([0-9a-f]{40})`", SETUP.read_text(encoding="utf-8")).group(1)
        if checkout is None or subprocess.run(["git", "-C", str(checkout), "cat-file", "-e", commit],
                                              capture_output=True).returncode != 0:
            self.skipTest("no Book checkout holding the release commit (set BOOK_CHECKOUT): the hand-kept lists stand")

        def git(*args: str) -> str:
            return subprocess.run(["git", "-C", str(checkout), *args], capture_output=True, text=True,
                                  encoding="utf-8", check=True).stdout

        tree = set(git("ls-tree", "-r", "--name-only", commit, "devtools").splitlines())
        packs = "devtools/factory/book-template/packs/"
        pack_files = {path.split("/", 5)[-1] for path in tree if path.startswith(packs)}
        self.assertEqual(sorted(BOOK_SCRIPTS - tree), [], "a script the lists name is not in the release")
        self.assertEqual(sorted(PACK_SCRIPTS - pack_files), [], "a pack script the lists name is not in any pack")
        settings = json.loads(git("show", f"{commit}:.claude/settings.json"))
        ref = settings["extraKnownMarketplaces"]["book-plugins"]["source"]["ref"]
        self.assertEqual(ref, BOOK_PINS_PLUGIN)

    def test_every_flag_and_action_a_skill_passes_book_is_its_subcommands_in_the_release(self):
        # The command names alone missed a renamed flag (`--expect-head`) or a dropped `pr` action; a flag is
        # checked against its own subcommand, read from the release's argparse parser (factory.parser()).
        checkout = book_checkout()
        commit = re.search(r"at commit `([0-9a-f]{40})`", SETUP.read_text(encoding="utf-8")).group(1)
        if checkout is None or subprocess.run(["git", "-C", str(checkout), "cat-file", "-e", commit],
                                              capture_output=True).returncode != 0:
            self.skipTest("no Book checkout holding the release commit (set BOOK_CHECKOUT)")
        cli = release_cli(checkout, commit)
        self.assertIn("pr", cli)
        used: set[tuple[str, str, str]] = set()
        for rel, text in texts().items():
            for line in text.splitlines():
                for found in re.finditer(r"book\.py ([a-z][a-z-]*)", line):
                    name = found.group(1)
                    command = "book" if name in BOOK_STEPS else name
                    if command not in cli:
                        continue  # not a command (prose after the path); the command-name test owns those
                    rest = line[found.end():].split("`")[0]
                    if name in BOOK_STEPS:
                        used.add((rel, command, name))
                    used |= {(rel, command, flag) for flag in re.findall(r"(?<![\w-])(--[a-z][a-z-]*)", rest)}
                    choice = re.match(r" ([A-Za-z][A-Za-z-]*)", rest)
                    if choice and cli[command]["choices"] and name not in BOOK_STEPS:
                        used.add((rel, command, choice.group(1)))
        self.assertGreater(len(used), 10)
        unknown = sorted(f"{rel}: book {command} {word}" for rel, command, word in used
                         if word not in cli[command]["flags"] + cli[command]["choices"])
        self.assertEqual(unknown, [], "a flag or action the skills pass that its subcommand in the release does not define")


class SetupPinTests(unittest.TestCase):
    def test_setup_checks_the_clone_against_the_release_commit(self):
        # A tag can be moved or re-pushed: the clone is checked against the commit the release was cut from.
        text = SETUP.read_text(encoding="utf-8")
        commit = re.search(r"at commit `([0-9a-f]{40})`", text)
        self.assertIsNotNone(commit, "the setup skill names the release's full commit id")
        tree = re.search(r"whose tree .*? is `([0-9a-f]{40})`", text)
        self.assertIsNotNone(tree, "the setup skill names the release's tree id too")
        # The skills carry no command that downloads: the person's commands are the README's, for that one commit.
        readme = (PLUGIN / "README.md").read_text(encoding="utf-8")
        self.assertIn(f'fetch --quiet --depth 1 https://github.com/SalmanslK/book-boilerplate {commit.group(1)}', readme)
        for path in sorted((PLUGIN / "skills").rglob("*.md")):
            self.assertNotRegex(path.read_text(encoding="utf-8"), r"fetch[^\n]*https?://|curl |wget ", path.parent.name)
        self.assertIn('git -C "<folder>/book" rev-parse HEAD "HEAD^{tree}"', text)
        self.assertIn("stop", text[text.index('"HEAD^{tree}"'):][:500])
        self.assertNotIn("git clone", text, "a clone follows a tag or a branch, which can move")

    def test_the_pinned_tree_and_tag_are_the_commits_where_a_book_checkout_is_at_hand(self):
        # CI fetches the pinned commit and tag (.github/workflows/tests.yml), so a wrong tree or a tag cut from
        # another commit fails there; locally it runs where BOOK_CHECKOUT holds the commit.
        release, commit, tree = book_pin.pin()
        checkout = book_checkout()
        if checkout is None or subprocess.run(["git", "-C", str(checkout), "cat-file", "-e", commit],
                                              capture_output=True).returncode != 0:
            self.skipTest("no Book checkout holding the release commit (set BOOK_CHECKOUT)")

        def rev(name: str) -> str:
            found = subprocess.run(["git", "-C", str(checkout), "rev-parse", "--verify", "--quiet", name],
                                   capture_output=True, text=True)
            return found.stdout.strip()

        self.assertEqual(rev(f"{commit}^{{tree}}"), tree, "the setup skill's tree is not the commit's")
        self.assertEqual(rev(f"refs/tags/{release}^{{commit}}"), commit,
                         f"the tag {release} is missing from the checkout or names another commit")

    def test_upgrade_fetches_only_the_pinned_commit_and_never_waves_a_difference_through(self):
        text = SETUP.with_name("..").resolve().joinpath("upgrade", "SKILL.md").read_text(encoding="utf-8")
        self.assertNotIn("git clone", text)
        self.assertNotIn("unverified", text)
        self.assertIn('rev-parse HEAD "HEAD^{tree}"', text)


class ReleaseTextTests(unittest.TestCase):
    def test_each_readme_names_the_pinned_tag_and_commit(self):
        release, commit, _ = book_pin.pin()
        for readme in (ROOT / "README.md", PLUGIN / "README.md"):
            text = readme.read_text(encoding="utf-8")
            with self.subTest(readme.relative_to(ROOT).as_posix()):
                self.assertTrue(release in text, f"name the release tag {release}")
                self.assertTrue(commit[:12] in text, f"name the release commit's first 12 characters, {commit[:12]}")

    def test_the_changelogs_top_heading_is_the_plugin_version(self):
        version = json.loads(PLUGIN_JSON.read_text(encoding="utf-8"))["version"]
        top = re.search(r"(?m)^## (.+)$", (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")).group(1).strip()
        self.assertEqual(top, version, "the top CHANGELOG heading is the release plugin.json names, nothing else")


if __name__ == "__main__":
    unittest.main()
