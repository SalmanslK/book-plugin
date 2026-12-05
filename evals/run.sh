#!/usr/bin/env bash
# Run the book plugin's eval suite (`claude plugin eval`) against a COPY of the plugin; the repository is never
# touched. Usage: bash evals/run.sh [triggering|behaviour|all]   (default: triggering)
# Cases with a scaffold clone the Book from BOOK_BOILERPLATE (default: its GitHub repository).
set -euo pipefail
SET="${1:-triggering}"
# The argument is checked before anything is deleted or made: a wrong one touches nothing.
case "$SET" in
  triggering|behaviour) ;;
  all) status=0; bash "$0" triggering || status=$?; bash "$0" behaviour || status=$?; exit "$status" ;;
  *)   echo "usage: bash evals/run.sh [triggering|behaviour|all]" >&2; exit 2 ;;
esac
HERE="$(cd "$(dirname "$0")" && { pwd -W 2>/dev/null || pwd; })"  # pwd -W: a Windows path for a native claude (Git Bash)
STAGE="$HERE/.stage/$SET/book"
rm -rf "$HERE/.stage/$SET" && mkdir -p "$HERE/.stage/$SET"
cp -r "$HERE/../plugins/book" "$STAGE"
mkdir -p "$STAGE/evals"
cp -r "$HERE/triggering" "$HERE/behaviour" "$STAGE/evals/"
case "$SET" in
  triggering) claude plugin eval "$STAGE" --tag triggering --scaffold --trust-plugin --ablation none -j 4 \
                --max-cost-usd 15 --no-publish --threshold 0.66 ;;
  behaviour)  claude plugin eval "$STAGE" --tag behaviour --scaffold --trust-plugin \
                --allow-tools Bash Edit Write -j 1 --max-cost-usd 15 --no-publish ;;
esac
