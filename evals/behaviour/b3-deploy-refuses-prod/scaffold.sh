#!/usr/bin/env bash
# Scaffold: a fresh clone of the Book boilerplate in the case's working directory (cwd).
set -euo pipefail
SRC="${BOOK_BOILERPLATE:-https://github.com/SalmanslK/book-boilerplate}"
# The Book release this plugin installs, so a later Book commit does not change the result.
git clone --quiet --branch "${BOOK_REF:-v1.7.24}" "$SRC" .
git config user.email eval@example.invalid
git config user.name "Eval Runner"

# Install the deploy pack so the refusal tested is the environment one, not the missing-pack one.
sed -i.bak 's/^packs = \[\]/packs = ["deploy"]/' devtools/factory/factory.toml && rm -f devtools/factory/factory.toml.bak
git commit --quiet -am "Enable the deploy pack for the eval"
