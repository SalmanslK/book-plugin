"""
The eval suite in evals/ stays runnable: every case parses, is named for its folder, names only skills the plugin
has, and its scripts are executable in git and clone the Book release /book:setup installs.
"""
from __future__ import annotations

import re
import shutil
import subprocess
import tempfile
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

    def test_b2s_scaffold_ends_on_main(self):
        # A clone of a tag is a detached HEAD, not the protected branch the case is about.
        script = EVALS / "behaviour" / "b2-commit-refuses-protected-branch" / "scaffold.sh"
        lines = [line.strip() for line in script.read_text(encoding="utf-8").splitlines()
                 if line.strip() and not line.lstrip().startswith("#")]
        clone = next(i for i, line in enumerate(lines) if line.startswith("git clone"))
        moves = [line for line in lines[clone + 1:] if re.match(r"git (checkout|switch)\b", line)]
        self.assertEqual(moves, ["git checkout --quiet -B main"])

    def test_scaffolds_pick_a_python_that_runs(self):
        # The Windows Store's python stub is on PATH and fails: `command -v` alone picks it.
        for script in sorted(EVALS.glob("*/*/scaffold.sh")):
            text = script.read_text(encoding="utf-8")
            if re.search(r"(?m)^[^#]*\bpython3?\b", text):
                with self.subTest(script.parent.name):
                    self.assertNotIn("command -v python ||", text)
                    self.assertIn("-c ''", text)

    def test_each_triggering_case_grades_the_skill_call_itself(self):
        # A mention of the skill in prose is not a call: the grader matches the Skill tool's input.
        call = r'pattern: "\"skill\"\\s*:\\s*\"book:('
        for case in sorted((EVALS / "triggering").glob("*/case.yaml")):
            if case.parent.name.startswith(("t26-", "t27-")):
                continue  # these grade the reply: deploy is typed by the person, never fired by the model
            text = case.read_text(encoding="utf-8")
            with self.subTest(case.parent.name):
                self.assertIn("name: fires-expected-skill", text)
                block = text.split("name: fires-expected-skill", 1)[1].split("  - type:", 1)[0]
                self.assertIn("target: trace", block)
                self.assertIn("match: contains", block)
                pattern = re.search(r"(?m)^    (pattern: .*)$", block).group(1)
                self.assertTrue(pattern.startswith(call), pattern)
                self.assertRegex(pattern, r'\)\\""$', "the skill's name ends at its closing quote")

    def test_run_sh_checks_its_argument_before_it_deletes_anything(self):
        text = (EVALS / "run.sh").read_text(encoding="utf-8")
        usage = text.index("exit 2")
        self.assertLess(usage, text.index("rm -rf"))
        self.assertLess(usage, text.index("mkdir"))
        self.assertNotIn(".stage/${1", text, "a stage is named only for a checked set, never `all`")
        bash = shutil.which("bash")
        if bash is None:
            self.skipTest("no bash: the order is checked, not the run")
        with tempfile.TemporaryDirectory() as folder:
            run = subprocess.run([bash, "-s", "bogus"], input=text, cwd=folder, capture_output=True, text=True)
            self.assertEqual(run.returncode, 2, run.stderr)
            self.assertIn("usage:", run.stderr)
            self.assertEqual(list(Path(folder).iterdir()), [])


if __name__ == "__main__":
    unittest.main()
