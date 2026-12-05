"""
The eval suite in evals/ stays runnable: every case parses, is named for its folder, names only skills the plugin
has, and its scripts are executable in git and clone the Book release /book:setup installs.
"""
from __future__ import annotations

import re
import subprocess
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
EVALS = ROOT / "evals"
SKILLS = {path.parent.name for path in (ROOT / "plugins" / "book" / "skills").glob("*/SKILL.md")}


def setup_release() -> str:
    text = (ROOT / "plugins" / "book" / "skills" / "setup" / "SKILL.md").read_text(encoding="utf-8")
    return re.search(r"The Book release this plugin installs:\*\* `(v\d+\.\d+\.\d+)`", text).group(1)


def git_mode(path: Path) -> str:
    rel = path.relative_to(ROOT).as_posix()
    out = subprocess.run(["git", "ls-files", "-s", "--", rel], cwd=ROOT, capture_output=True, text=True).stdout
    return out.split(" ", 1)[0] if out else ""


class EvalCaseTests(unittest.TestCase):
    def cases(self) -> list[Path]:
        found = sorted(EVALS.glob("*/*/case.yaml"))
        self.assertGreater(len(found), 40)
        return found

    def test_each_case_is_named_for_its_folder_and_has_a_prompt_and_graders(self):
        for case in self.cases():
            text = case.read_text(encoding="utf-8")
            with self.subTest(case.parent.name):
                self.assertRegex(text, r'(?m)^schema_version: "1\.0"$')
                self.assertEqual(re.search(r"(?m)^name: (\S+)$", text).group(1), case.parent.name)
                self.assertRegex(text, r"(?m)^  prompt: ")
                self.assertRegex(text, r"(?m)^graders:$")
                self.assertIn(case.parent.parent.name, re.search(r"(?m)^tags: \[(.*)\]$", text).group(1))

    def test_every_skill_a_case_names_exists(self):
        for case in self.cases():
            text = case.read_text(encoding="utf-8")
            for skill in re.findall(r"\bbook:([a-z][a-z-]+)", text):
                with self.subTest(case=case.parent.name, skill=skill):
                    self.assertIn(skill, SKILLS)

    def test_every_scaffold_a_case_names_is_there(self):
        for case in self.cases():
            match = re.search(r"(?m)^  scaffold_script: (\S+)$", case.read_text(encoding="utf-8"))
            if match:
                with self.subTest(case.parent.name):
                    self.assertTrue((case.parent / match.group(1)).is_file())

    def test_scripts_are_executable_in_git_and_clone_the_installed_release(self):
        release = setup_release()
        scripts = sorted(EVALS.glob("*/*/scaffold.sh"))
        self.assertGreater(len(scripts), 0)
        for script in scripts + [EVALS / "run.sh"]:
            with self.subTest(script.relative_to(ROOT).as_posix()):
                self.assertEqual(git_mode(script), "100755")
        for script in scripts:
            with self.subTest(script.parent.name):
                self.assertIn(f'--branch "${{BOOK_REF:-{release}}}"', script.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
