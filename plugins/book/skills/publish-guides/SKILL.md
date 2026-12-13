---
name: publish-guides
description: >
  Use when the FE team needs the current guides on Drive — after a guide changes, or when the Drive copy
  has drifted (missing, renamed or duplicated Docs). Publishes every guide in
  docs/fe-integration-guides/ as a Google Doc, updating each in place so no link breaks. Not for writing
  or correcting a guide (that happens in the repository) or for any other Doc.
---

You are publishing **the repository's front-end integration guides to the FE team's Google Drive folder**.

The FE team does not read this repository. They read the Drive folder (`https://drive.google.com/drive/folders/<id>`,
the id owned by `[fe_guides] drive_folder_id` in `devtools/factory/factory.toml` and printed by `python
devtools/book.py config fe_guides.drive_folder_id`), one Google Doc per guide, and they bookmark, link and comment on
those Docs. **A Doc's URL is a promise**, and this skill keeps it.

*The Book's command is `book`: `python devtools/book.py <command>` from the project's root.*
*No Book here?* A repository without `devtools/book.py` has no Book yet: say so, offer `/book:setup`, which installs one, and do nothing else.
*The base branch is the project's `base_ref`: `python devtools/book.py config base_ref` prints it (`book init` set it from the base-branch answer). `<base_ref>` below is what it prints; the base branch is that name without `origin/`.*
*An older Book?* One before 1.7.0 has no `devtools/skills/`, where the script lives: say `/book:upgrade` brings it, and stop.

**This Book needs the fe-guides pack.** Read the packs with `python devtools/book.py config --json book.packs`. If
they do not name `fe-guides`, stop: say in one line that this Book has no front-end integration guides for this
skill, and do nothing else.

---

## The contract

- **`docs/fe-integration-guides/` is the source of truth. Drive is a rendition.** A guide is edited in the
  repository, in the same change that alters the API (that rule is in `CLAUDE.md`), then published. Edits made in a
  Doc are overwritten on the next publish; the banner under every Doc's title says so.
- **One guide, one Doc, matched by title.** A Doc's title is the guide's H1, exactly (`Companies — front-end
  integration guide`). Nothing else pairs them.
- **A Doc is updated in place, never replaced.** Its id, and so its URL, is the same after every publish and rename.
- **Nothing on Drive is ever deleted by this skill**: not a superseded Doc, a duplicate, or a file that is not ours.
  Deleting is a person's decision, made in the Drive UI. The skill reports what it left alone and why.
- **Every guide ships, or the run is not done.** `api-conventions.md` is a guide like any other; a module guide the
  FE team has not asked for yet is still published.

**Publish only through rclone, never the Drive connector.** The connector cannot replace a Doc's content: "updating"
through it makes a second Doc, the old URL goes stale and the folder fills with duplicates. rclone imports Markdown
as a Doc, updates a Doc of the same name in place and renames server-side, keeping the id. The connector is for
reads only (listing the folder, reading a banner).

**rclone with a `gdrive` remote is a one-time setup per developer**, and every error the script or rclone prints has a
known meaning, both in [`references/setup-and-troubleshooting.md`](references/setup-and-troubleshooting.md): read it
when `rclone` or the remote is missing, or a run fails. A failure that table does not explain stops the publish: tell
the user what failed, and publish nothing.

---

## Running it

Everything mechanical is in `devtools\skills\Publish-FeGuidesToDrive.ps1` (`Get-Help` it for its parameters). The
skill's own work is what a script cannot do: **deciding which existing Doc is which guide, and getting the user's
agreement before anything is renamed.**

### Step 1 — Stand on the branch you mean to publish

The banner in every Doc names the commit it was published from, and repository links inside the Docs point at that
branch on the Git host (the script writes Bitbucket-style `/src/<ref>` links; on another host they will not open, so
say so). **Publish from the base branch** (`<base_ref>`) unless the user asked for a preview of a feature branch: the
FE team reads these Docs as the integration branch's truth, and a guide for an unmerged endpoint is a promise the API
does not keep yet.

The script refuses a dirty `docs/fe-integration-guides/` and warns when the ref is not the base branch. If the working
tree is on something else, or another session is using it, **do not switch branches under them**: pass
**`-Worktree -WorktreeRoot <root>`**. The script fetches `origin`, adds a detached worktree at `<base_ref>` in
`<root>\<repository name>\fe-guides-<base branch>-<time>`, publishes from it and removes it at the end, whether or
not the publish worked. `<root>` is where the person's own instructions put worktrees; with none named, ask.
`-WhatIf` shows the path and git commands without running them. A Book at 1.7.7 or earlier hard-codes `origin/dev`
here: `/book:upgrade` first if the base is another branch. **A dry run does not need the worktree.**

### Step 2 — Dry run, and read the two lists at the bottom

**The script needs Windows PowerShell** (`powershell`; it reads `%TEMP%` and `%LOCALAPPDATA%`), so `pwsh` on macOS or
Linux cannot run it. Elsewhere, say so and stop; publish from a Windows machine.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File devtools\skills\Publish-FeGuidesToDrive.ps1 -DryRun
```

Nothing is renamed, created or uploaded; on Drive it only reads (an `lsjson` of the folder, the first 1,500 bytes of
each matched Doc for its banner, and an `rclone copy --dry-run`). The table says what each guide would get:
`current`, `would update` or `would create`. Below it, two lists:

- **"Docs in the folder that match no guide's H1"**: an old or hand-typed title, a duplicate, or something not ours.
- **`would create` rows**: guides with no Doc of the right title.

A heading that does not print means that list is empty. **When the question was "is the Drive copy up to date?",
this is the whole job**: report the `Result` line and the two lists, and stop; nothing is published for a question.

Both lists empty: go to Step 4. Both with entries: most are the same Docs seen from two sides, which is Step 3.

### Step 3 — Matching: pair old titles with guides, then get agreement

Follow [`references/matching-docs.md`](references/matching-docs.md): the project's known pairings, how titles drift,
reading a Doc's head, the rename map. Three rules hold even if you read nothing else:

- **One Doc per guide**; the second is left for the user to trash. The script refuses to run while two Docs share a title.
- **Unsure means unmatched.** A wrong rename moves someone's bookmark onto the wrong content.
- **Never rename without showing the user the map (old title → new title) and getting a yes.**

### Step 4 — Publish

**First the dry run, then a yes.** Publishing overwrites the FE team's Google Docs, edits made in a Doc included.
Dry-run first (or reuse Step 3's table when nothing changed since), show its table (each guide: create, update or
current), and run it for real only on the person's yes in this turn.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File devtools\skills\Publish-FeGuidesToDrive.ps1 -Verify [-Worktree -WorktreeRoot <root>] [-RenameMap <path>]
```

In order: the renames, a first upload of guides with no Doc (so they have ids), then every guide not already
current, staged with the provenance banner under its H1, links between guides rewritten to the sibling Doc's URL, and
`../x.md` links rewritten to the file on the published ref. A Doc whose banner already names the guide's current
commit and text fingerprint is skipped as `current`; `-Force` publishes it anyway (a Doc edited by hand that must be
put back).

**A run that fails part-way** leaves the folder partly published. Report exactly what landed (renamed, created,
updated) and what did not, say the folder is partly published, and rerun once the cause is fixed; never report it as
published.

### Step 5 — Verify, then report

- **`-Verify` does the checking.** It reads the folder again until every guide has one Doc whose banner names the
  guide's commit (Drive's export can lag by seconds: up to `-VerifyTries` (4) times, `-VerifyDelaySeconds` (15)
  apart), then reads every Doc this run touched for the banner under its H1 and no `](something.md)` link left. It
  prints `Verify: all <n> guides current`, or **`STILL STALE after <n> tries`** with each stale guide, and exits 1.
  Stale is never success: find out why (banner not read back, a twin Doc, a failed upload) before reporting.
- Without `-Verify`: a dry run whose `Result:` is `<n> current` and nothing else (once more if Drive lags), and one
  updated Doc read with `rclone cat`.
- **Report the table**: guide, action, commit, URL, plus the unmatched Docs and what you concluded about each. If any
  Doc was renamed, say so: the URL is unchanged, but the name in the folder is not.

---

## Do not

- **Create a Doc "just this once" by another route.**
- **Merge FE edits found in a Doc into the upload.** Repo wins. If their edit is right, it is a defect or a BA
  question: log it with `/book:raise`, fix the guide through a PR, then publish. If wrong, the next publish
  overwrites it, as the banner said.
- **Rename anything without showing the map first**, or guess a pairing to shorten the unmatched list.
- **Trash, move or "tidy" anything in the folder.** Report it.
- **Put the folder id anywhere but `[fe_guides] drive_folder_id`** (`book verify` N17 fails a copy), or the rclone
  token anywhere at all.

## What next

- Hand the report's URLs to the FE team; a renamed Doc keeps its URL.
- Unmatched Docs and `… (copy)` duplicates: the person decides and trashes them by hand.
- A guide found wrong while publishing: fix it in the repository first (`/book:raise defect` if the code is wrong),
  then publish again.
- **In a flow** (`/book:flow`): `new-fsd-revision` → `/book:progress`; `finish-feature` → `/book:progress`; `after-merge` → `/book:check-sources`; `guides-drift` → done.
