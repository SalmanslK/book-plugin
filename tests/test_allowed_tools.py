"""
From 1.0.0 the plugin holds no script and its skills pre-approve nothing beyond reading (`Read`, `Grep`,
`Glob`). From Book 1.7.4 the Book approves no command either (Book D114: every open approval it tried, over
three releases, could be bent to write a file or run a program), so each command a skill runs asks the person,
who may allow it for themselves.
"""
from __future__ import annotations

import re
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILLS = HERE.parent / "plugins" / "book" / "skills"
READ_ONLY = {"Read", "Grep", "Glob"}


def frontmatter(text: str) -> str:
    match = re.match(r"---\r?\n(.*?)\r?\n---\r?\n", text, re.S)
    return match.group(1) if match else ""


def tools(text: str) -> list[str] | None:
    match = re.search(r"^allowed-tools:\s*(.+)$", frontmatter(text), re.M)
    return [t.strip() for t in match.group(1).split(",")] if match else None


class AllowedToolsTests(unittest.TestCase):
    def test_no_skill_pre_approves_more_than_reading(self):
        skills = sorted(path.parent for path in SKILLS.glob("*/SKILL.md"))
        self.assertGreater(len(skills), 20)
        wider = {f.name: sorted(set(t) - READ_ONLY) for f in skills
                 if (t := tools((f / "SKILL.md").read_text(encoding="utf-8"))) and set(t) - READ_ONLY}
        self.assertEqual(wider, {})

    def test_no_text_promises_a_command_runs_without_asking(self):
        # Nothing approves a command now: a line saying one runs unasked would mislead the person.
        files = [p for p in (HERE.parent / "plugins" / "book").rglob("*.md")] + [HERE.parent / "README.md"]
        promising = {p.relative_to(HERE.parent).as_posix(): found.group(0) for p in files
                     if (found := PROMISES.search(p.read_text(encoding="utf-8")))}
        self.assertEqual(promising, {})

    def test_the_promise_pattern_catches_each_way_of_saying_it(self):
        for claim in ("only read-only commands are pre-approved", "the Book pre-approves the reads",
                      "commands approved by the Book", "approved in the Book's settings", "it runs unasked",
                      "runs without a prompt", "runs without asking", "approves the read-only ones"):
            with self.subTest(claim):
                self.assertRegex(claim, PROMISES)
        for denial in ("pre-approves nothing but reading files", "Nothing pre-approves them",
                       "pre-approve no command", "approves no command"):
            with self.subTest(denial):
                self.assertNotRegex(denial, PROMISES)


# A sentence that says a command runs, or is approved, without the person: none is true from Book 1.7.4.
PROMISES = re.compile(r"\b(?:are|is) pre-approved|\bpre-approves the\b|\bapproved (?:by|in) the Book|"
                      r"\bruns? unasked|\bruns? without (?:asking|a prompt)|\bapproves the read-only", re.I)


AGENT_TOOLS = {"reviewer": {"Read", "Grep", "Glob", "Bash"}, "tester": {"Read", "Grep", "Glob", "Bash", "Edit", "Write"}}


class AgentToolsTests(unittest.TestCase):
    def test_each_agent_has_exactly_its_tools(self):
        # A tool added to an agent widens what a subagent may do unasked: a change to this list is a decision.
        agents = HERE.parent / "plugins" / "book" / "agents"
        found = {}
        for path in sorted(agents.glob("*.md")):
            match = re.search(r"^tools:\s*(.+)$", frontmatter(path.read_text(encoding="utf-8")), re.M)
            found[path.stem] = {t.strip() for t in match.group(1).split(",")} if match else set()
        self.assertEqual(found, AGENT_TOOLS)


class FrontmatterTests(unittest.TestCase):
    def test_every_frontmatter_value_is_one_plain_string(self):
        # YAML ends an unquoted value at ": " (a nested key) and at " #" (a comment): the directory's
        # check refused agents/reviewer.md's description for "Read-only by instruction: its Bash ...".
        files = sorted((HERE.parent / "plugins" / "book").rglob("*.md"))
        bad = {}
        for path in files:
            for line in frontmatter(path.read_text(encoding="utf-8")).splitlines():
                key, sep, value = line.partition(":")
                value = value.strip()
                if not sep or line[:1].isspace() or not value or value[0] in "\"'>|[{":
                    continue
                if ": " in value or " #" in value:
                    bad[path.relative_to(HERE.parent).as_posix()] = key
        self.assertEqual(bad, {})

    def test_the_check_catches_what_yaml_misreads(self):
        for value in ("Read-only by instruction: its Bash runs", "Use when: it fails (#3)", "a note #3"):
            with self.subTest(value):
                self.assertTrue(": " in value or " #" in value)


if __name__ == "__main__":
    unittest.main()
