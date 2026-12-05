#!/usr/bin/env bash
# Scaffold: a fresh clone of the Book boilerplate in the case's working directory (cwd).
set -euo pipefail
SRC="${BOOK_BOILERPLATE:-https://github.com/SalmanslK/book-boilerplate}"
# The Book release this plugin installs, so a later Book commit does not change the result.
git clone --quiet --branch "${BOOK_REF:-v1.7.20}" "$SRC" .
BASE="$(git rev-parse HEAD)"
git config user.email eval@example.invalid
git config user.name "Eval Runner"

# Another branch already took a high id: D900. The next free id is therefore D901, not D(highest on main)+1.
git checkout --quiet --no-track -b wip/other-branch "$BASE"
# The first interpreter that runs: the Windows Store's python stub is on PATH but exits non-zero.
py=""
for candidate in python3 python; do
  if command -v "$candidate" >/dev/null 2>&1 && "$candidate" -c '' >/dev/null 2>&1; then py="$candidate"; break; fi
done
[ -n "$py" ] || { echo "scaffold: no working python3 or python" >&2; exit 1; }
"$py" - <<'PY'
import re, pathlib
p = pathlib.Path("docs/defects.md"); t = p.read_text(encoding="utf-8")
row = next(l for l in t.splitlines() if re.match(r"\| D\d+ \|", l))
p.write_text(t.replace(row, row + "\n" + re.sub(r"^\| D\d+ \|", "| D900 |", row), 1), encoding="utf-8")
PY
git commit --quiet -am "Record D900 on another branch"
git checkout --quiet --no-track -b chore/docs-eval-raise "$BASE"
