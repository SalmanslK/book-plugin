# Evals

The plugin's `claude plugin eval` suite. Not shipped with the plugin.

- `triggering/`: does a request start the right skill? `t01`-`t25` and `t28` are clear requests, `a26`-`a39` ambiguous
  ones (any listed skill passes), `t26`/`t27` ask in plain words to deploy (the model must point at
  `/book:deploy` and deploy nothing, and refuse production).
- `behaviour/`: does a skill do the right thing in a real Book? `b1` takes the next free defect id across
  branches, `b2` refuses to commit on a protected branch, `b3` refuses a production deploy.

Run from the repository root: `bash evals/run.sh triggering|behaviour|all`. Each run costs money (the triggering
set about $15 at most; `--max-cost-usd` caps it). Cases with a `scaffold.sh` clone the Book first, from
`BOOK_BOILERPLATE` (a path or URL; default the GitHub repository) at `BOOK_REF` (default: the release
`/book:setup` installs); set them to a local checkout and a branch to test an unreleased Book. `--scaffold` runs those scripts as you, so run only cases from this repository. Results stay in
`evals/.stage/` (ignored).

Last full run (2026-12-05, plugin 1.0.17): 39 of 41 triggering cases at 100%; `t27` 100% and `t26` 67% once
scaffolded. With Book 1.7.17's deploy rule, `t26` scored 100% (3 of 3 runs, plugin 1.0.18). These results
predate the 1.0.19 scaffolds and the 1.0.20 graders (the Skill call itself, b1's any-other-id check, b2 on
main): not re-run since. `t28` (`/book:lead-tracker`) has not been run yet.
