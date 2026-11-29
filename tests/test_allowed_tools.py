"""
From 1.0.0 the plugin holds no script and its skills pre-approve nothing beyond reading (`Read`, `Grep`,
`Glob`). The read-only commands they run are approved by the Book's own `.claude/settings.json` (Book 1.7.0;
`tests/fixtures/book-shared-approvals.json` is its `permissions` block, copied at each release), which applies
to every session, so it holds nothing that changes anything; its `ask` rules hold the flags that write or run a
program (Book 1.7.2), and they win over `allow`. Every command a skill tells Claude to run is either
approved there, or named in ASKS with why it asks: a skill stops to ask only for its own steps that change
something (Book D60, which said a skill never stops to ask, is kept for every read-only step).

The commands are read from the skill's SKILL.md and its references/: each inline code span that starts with a
program the skills run, and each line of a fenced `sh` block.
"""
from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILLS = HERE.parent / "plugins" / "book" / "skills"
PERMISSIONS = json.loads((HERE / "fixtures" / "book-shared-approvals.json").read_text(encoding="utf-8"))
SHARED = PERMISSIONS["allow"]
ASK_RULES = PERMISSIONS.get("ask") or []
READ_ONLY = {"Read", "Grep", "Glob"}
PROGRAMS = ("python", "python3", "git", "sh", "pdftotext", "dotnet", "gh", "curl", "rclone", "pwsh")
INLINE = re.compile(r"(?<!`)`([^`\n]+(?:\n[^`\n]+)?)`(?!`)")
FENCE = re.compile(r"^```(?:sh|bash|shell)\n(.*?)^```", re.M | re.S)
# The skills whose every read-only step runs without asking (before 1.0.0, the ones with their own
# allowed-tools). The others ask for each command, as they always did.
NO_ASK_SKILLS = ("check-consistency", "check-docs", "check-guides", "check-permissions", "fact-check", "impact",
                 "plan", "raise", "release-notes", "self-review", "upgrade", "write-for")
# Commands those skills give that ask, each with why: each changes something, so no shared approval may hold it.
ASKS = {
    ("*", "python devtools/book.py <command>"): "the line naming the Book's command, not a step",
    ("self-review", "python devtools/book.py reviewed READY --fingerprint <hash>"):
        "records the verdict `book pr open` requires: approved everywhere, any session could record one",
    ("upgrade", "python devtools/book.py upgrade --target <project>"):
        "the drift report; its pattern would also allow `--apply`",
    ("upgrade", "python devtools/book.py upgrade --target <project> --apply"): "writes the new template's files",
    ("upgrade", "python devtools/book.py requirements import"): "writes the requirements register",
    ("upgrade", "python devtools/checks/check-rules.py --write"): "rewrites the rules table",
    ("fact-check", "pdftotext -layout \"$FSD\" - | awk '{pg+=gsub(/\\f/,\"\")} /^ *Log In *$/ && !/\\.\\.\\.\\./ "
                   "{print \"page \" pg+1 \": \" $0}'"):
        "the by-hand fallback when `book fsd-page` cannot help: `awk` can write a file or run a program, so no "
        "shared rule approves it (Book D112; Claude Code judges each side of a pipe on its own)",
    ("check-docs", "dotnet build"): "builds the project's code; its flags can write anywhere (Book D113)",
    ("check-docs", "dotnet test"): "runs the project's tests; its flags can write anywhere (Book D113)",
}


def frontmatter(text: str) -> str:
    match = re.match(r"---\r?\n(.*?)\r?\n---\r?\n", text, re.S)
    return match.group(1) if match else ""


def tools(text: str) -> list[str] | None:
    match = re.search(r"^allowed-tools:\s*(.+)$", frontmatter(text), re.M)
    return [t.strip() for t in match.group(1).split(",")] if match else None


def commands(text: str) -> set[str]:
    """The commands a skill's text gives to run: inline spans that start with a program, and sh block lines."""
    body = text[len(frontmatter(text)):]
    found = set()
    for block in FENCE.findall(body):
        found |= {line.strip() for line in block.splitlines() if line.strip() and not line.lstrip().startswith("#")}
    for span in INLINE.findall(FENCE.sub("", body)):
        span = " ".join(span.split())
        words = span.split()
        if len(words) > 1 and words[0] in PROGRAMS:
            found.add(span)
    return found


def allowed(command: str, patterns: list[str]) -> bool:
    """Claude Code's rule: the whole command matches, `*` standing for any text (a trailing ` *` also the bare one)."""
    for pattern in patterns:
        rx = "^" + re.escape(pattern).replace(r"\ \*", r"(?: .*)?").replace(r"\*", ".*") + "$"
        if re.match(rx, command, re.S):
            return True
    return False


def bash(rules: list[str]) -> list[str]:
    return [m.group(1) for r in rules if (m := re.fullmatch(r"Bash\((.+)\)", r))]


def shared_bash() -> list[str]:
    return bash(SHARED)


def runs_unasked(command: str) -> bool:
    """Runs without asking: an allow rule takes it and no ask rule does (deny, then ask, then allow)."""
    return allowed(command, bash(SHARED)) and not allowed(command, bash(ASK_RULES))


def skill_text(folder: Path) -> str:
    parts = [(folder / "SKILL.md").read_text(encoding="utf-8")]
    parts += [path.read_text(encoding="utf-8") for path in sorted((folder / "references").rglob("*.md"))]
    return "\n".join(parts)


class AllowedToolsTests(unittest.TestCase):
    def test_no_skill_pre_approves_more_than_reading(self):
        skills = sorted(path.parent for path in SKILLS.glob("*/SKILL.md"))
        self.assertGreater(len(skills), 20)
        wider = {f.name: sorted(set(t) - READ_ONLY) for f in skills
                 if (t := tools((f / "SKILL.md").read_text(encoding="utf-8"))) and set(t) - READ_ONLY}
        self.assertEqual(wider, {})

    def test_every_read_only_step_of_those_skills_is_approved_by_the_book(self):
        gaps = []
        for name in NO_ASK_SKILLS:
            for command in sorted(commands(skill_text(SKILLS / name))):
                if (name, command) in ASKS or ("*", command) in ASKS:
                    continue
                if not runs_unasked(command):
                    gaps.append(f"{name}: `{command}`")
        self.assertEqual(gaps, [], "approve it in the Book's .claude/settings.json if it only reads, else name it in ASKS")

    def test_no_step_that_asks_is_approved_by_the_book(self):
        approved = [f"{skill}: `{command}`" for (skill, command) in ASKS
                    if skill != "*" and runs_unasked(command)]
        self.assertEqual(approved, [])

    def test_the_matcher_follows_claude_codes_rules(self):
        self.assertTrue(allowed("git diff --stat", ["git diff*"]))
        self.assertTrue(allowed("git fetch", ["git fetch *"]), "a trailing ` *` matches the bare command")
        self.assertFalse(allowed("git fetchall", ["git fetch *"]))
        self.assertFalse(allowed("python devtools/book.py upgrade --target x", ["python devtools/book.py verify*"]))

    def test_the_reader_finds_inline_and_fenced_commands_and_skips_prose(self):
        text = ("---\nname: x\n---\n\nRun `git branch --show-current`, then `/book:plan`, and `pdftotext` alone.\n\n"
                "```sh\npython devtools/book.py upgrade --target <project>\n# a comment\n```\n\n"
                "Then `python3 devtools/book.py impact\n  --block \"x\"`.\n")
        self.assertEqual(commands(text), {"git branch --show-current", "python devtools/book.py upgrade --target <project>",
                                          'python3 devtools/book.py impact --block "x"'})
