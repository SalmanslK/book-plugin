# Upgrading a Book older than 1.7

Read by [`../SKILL.md`](../SKILL.md) only when the installed `book_version` is below 1.7.

**The move onto this plugin (template 1.3.0).** A Book from before it gets `WRONG` lines for each
step: enable `book@book-plugins` in `.claude/settings.json` (a project-edited file is a `CONFLICT`);
point `[review_scope]` at `book:peer-review/references/` and, for dotnet, `.claude/review/`; delete
the old skill and agent files the plugin now provides, once it is enabled, carrying any local edit
over first. Do all three in the upgrade's own commit.

**The old names' stubs.** Going to template 1.5.0 or later, each rename stub still under
`.claude/skills/` is `DROPPED`, and the report's note names the `/book:` skill each points at. The old
names stop working after this upgrade: delete those folders in the same pull request, and tell the team
the new names (the AI guide's *Old names* table lists them).

**Long-lived branches older than v1.4.0, going to 1.5.0.** Nothing to do first: never ask the person to
promote the base branch into `qa`, `uat` or `main` to take 1.5, which would release unfinished work. From
template 1.5.0 the pipelines' AI-files step judges a pull request into a branch whose Book is older than
v1.4.0 with that branch's own `factory.py`, as before, until a promotion brings it 1.5. The report names each
such protected branch for information; pass the note on and carry on.

## Going to 1.6

From 1.6 the Book's rules and defaults live in the Book's own files, and the project's files hold only
what is the project's. The report's section *The 1.6 move* says what `--apply` will do, and its *Diffs to
decide on* show each `CLAUDE.md` and `factory.toml` before and after the move; walk the person through
both, file by file.

- **`SPLIT` lines.** Each `CLAUDE.md` (and, for dotnet, `src/CLAUDE.md` and the nested ones under
  `src/<Name>.API/` and `src/<Name>.Persistence/`) loses the blocks that are the Book's and gains an
  import of `.claude/book/`; the project's own blocks stay, under their headings. The nested files are
  the project's now: **never delete one**, or Claude Code stops loading the stack's rules there.
  `factory.toml` loses the keys equal to the defaults, and gains `[book] type_source_from` and, for
  each Book file the project changed, a `[book] drift_accepted` entry.
- **`CONFIRM` lines** are the person's, each one:
  - read what each `CLAUDE.md` keeps: a block that says a Book rule in other words repeats it;
  - a `factory.toml` comment the split kept, and each setting or code rule the project had removed that
    the defaults now give again (named on the run that splits the file: set it again in `factory.toml`,
    or switch a code rule off with `[[code_rules]]`, its `id` and `enabled = false`);
  - `python devtools/book.py defects classify`, then `--apply` once the person has read it: each open
    defect's Type and Source;
  - `python devtools/book.py requirements import`, then `--apply`, where the project has
    `docs/Audit/spec-traceability.md` and no register yet: the requirements register, `docs/requirements/`. Read its own CONFIRM
    lines (an id held twice, a pass section to merge into its modules, columns kept in the evidence
    appendix); it is not OK when an audit cell was lost or a link broke;
  - `python devtools/checks/check-rules.py --write`: the enforced-rules table, which now names the
    Book's rules files;
  - `/book:check-sources` once: each open question's State, proposed for the person to approve.
- **`[book] drift_accepted`, `[book] declined` and a `CONFLICT`** from 1.6 on: settled as
  [the skill's *Book files the project changed*](../SKILL.md#book-files-the-project-changed) says.
