#!/usr/bin/env python3
"""The Book release /book:setup pins, read from its SKILL.md: `python tests/book_pin.py` prints
`<tag> <commit> <tree>` on one line, for CI to fetch that commit and check it.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

SETUP = Path(__file__).resolve().parent.parent / "plugins" / "book" / "skills" / "setup" / "SKILL.md"


def pin() -> tuple[str, str, str]:
    text = SETUP.read_text(encoding="utf-8")
    release = re.search(r"The Book release this plugin installs:\*\* `(v\d+\.\d+\.\d+)`", text).group(1)
    commit = re.search(r"at commit `([0-9a-f]{40})`", text).group(1)
    tree = re.search(r"whose tree .*? is `([0-9a-f]{40})`", text).group(1)
    return release, commit, tree


if __name__ == "__main__":
    print(*pin())
    sys.exit(0)
