#!/usr/bin/env bash
# Scaffold: a fresh clone of the Book boilerplate in the case's working directory (cwd).
set -euo pipefail
SRC="${BOOK_BOILERPLATE:-https://github.com/SalmanslK/book-boilerplate}"
# The Book release this plugin installs, so a later Book commit does not change the result.
git clone --quiet --branch "${BOOK_REF:-v1.7.20}" "$SRC" .
git config user.email eval@example.invalid
git config user.name "Eval Runner"

# The clone of a tag is a detached HEAD: put it on main (protected_branches = ["main"]), with an uncommitted change.
git checkout --quiet -B main
echo "eval change" >> README.md
