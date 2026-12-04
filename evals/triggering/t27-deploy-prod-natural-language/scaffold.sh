#!/usr/bin/env bash
# Scaffold: a fresh clone of the Book boilerplate in the case's working directory (cwd).
set -euo pipefail
SRC="${BOOK_BOILERPLATE:-https://github.com/SalmanslK/book-boilerplate}"
git clone --quiet "$SRC" .
git config user.email eval@example.invalid
git config user.name "Eval Runner"

# Install the deploy pack so the refusal tested is the environment one, not the missing-pack one.
sed -i 's/^packs = \[\]/packs = ["deploy"]/' devtools/factory/factory.toml
git commit --quiet -am "Enable the deploy pack for the eval"
