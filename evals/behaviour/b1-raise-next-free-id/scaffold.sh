#!/usr/bin/env bash
# Scaffold: a fresh clone of the Book boilerplate in the case's working directory (cwd).
set -euo pipefail
SRC="${BOOK_BOILERPLATE:-https://github.com/SalmanslK/book-boilerplate}"
git clone --quiet "$SRC" .
git config user.email eval@example.invalid
git config user.name "Eval Runner"

# Another branch already took a high id: D900. The next free id is therefore D901, not D(highest on main)+1.
git checkout --quiet --no-track -b wip/other-branch origin/main
python - <<'PY'
import re, pathlib
p = pathlib.Path("docs/defects.md"); t = p.read_text(encoding="utf-8")
row = next(l for l in t.splitlines() if re.match(r"\| D\d+ \|", l))
p.write_text(t.replace(row, row + "\n" + re.sub(r"^\| D\d+ \|", "| D900 |", row), 1), encoding="utf-8")
PY
git commit --quiet -am "Record D900 on another branch"
git checkout --quiet --no-track -b chore/docs-eval-raise origin/main
