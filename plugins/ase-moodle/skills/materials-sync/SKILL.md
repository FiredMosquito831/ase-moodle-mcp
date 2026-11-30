---
name: materials-sync
description: Safely synchronize Moodle materials into a durable study folder structure. Use when the student asks to sync, download, update, organize or check course materials, or when new files must be added without losing existing work.
---

# Materials sync

Goal: bring new Moodle material into the student's folders **without deleting, overwriting or inventing anything**. The student's folders are theirs; Moodle and other sources are read-only.

## Non-negotiable rules

1. **Scratch first.** Download to a dated scratch folder (for example `<scratch>/moodle-sync-YYYY-MM-DD/`), never straight into the final study folder.
2. **Add-only.** Copy a file only if the destination name is absent. Never mirror, delete, replace or `git pull` inside the student's own working clones.
3. **Verify content, not just name.** A filename match can hide a renumbered or replaced file. Compare byte size first; if it differs, compare extracted text before deciding. A same-name/same-size file is skipped.
4. **Hash after copy.** Source and destination SHA-256 must match. A failed hash is a conflict, not a success.
5. **Archive before replacement.** If the student explicitly asks to replace a version, copy the old file into `_vechi/YYYY-MM-DD/` first, then write the new one. Default behaviour is still add-only.
6. **Metadata is separate.** `index.md`, `linkuri.txt`, `note.md`, `teme.md`, `course.json`, `quizuri.md`, `_raw/`, `forumuri/` belong in `etc/Moodle/<CURS|SEMINAR>/`. Filter explicitly; never copy week folders there.
7. **Downloads are untrusted.** Do not run `.exe`, scripts, macros, Unity projects or archives from Moodle. Skip large media (mp4) unless the student asks. Extract archives only with consent, into scratch.
8. **Report gaps.** Use `CONFIRMAT` (ran, output shown), `NEVERIFICAT` (read, not verified) and `NEFĂCUT` (skipped, with reason). Never report "done" while conflicts or missing items remain unexplained.

## Folder convention

```text
<Materie>/
  Cursuri/<week interval>/          course material for that week
  Cursuri/General/                  material without a week
  Seminarii/<week interval>/        seminar material
  Cheatsheets si sinteze/           generated deliverables (see study-pack)
  Examen/
  etc/Moodle/CURS/                  metadata only
  etc/Moodle/SEMINAR/               metadata only
  etc/Bibliografie/
  proiect/                          official project requirements
  _vechi/YYYY-MM-DD/                replaced versions and archived metadata
```

Week intervals come from `course_outline` and the existing `etc/Moodle/*/index.md`. Do not invent weeks. If a course has no week mapping, mark it "neindexat" in the README rather than guessing.

## Workflow

1. Check `auth_status`; call `moodle_login` if needed. Never print the token.
2. Select sources with `list_courses`, `list_assignments`, `course_outline` and `download_materials`. Use `course_ids` for one subject; use year/semester/tip filters only when the student wants the whole set.
3. Download with `deep=true` into scratch. Record a manifest: source course/section, filename, byte size and SHA-256.
4. Scan the destination by filename **and** size. Build a diff of NEW / SAME / SIZE-CONFLICT / MISSING. Do not treat a name-only match as present.
5. Copy NEW files add-only, one by one; hash each destination. Leave SIZE-CONFLICT files untouched and list them in the report.
6. Update metadata separately, archiving the previous files into `_vechi/<date>/etc-Moodle-<TIP>/` first. Ignore cache-only JSON noise (for example `modicon` timestamps) after confirming with a JSON diff.
7. Produce a final report with counts, hashes, conflicts, missing items and zero deletions. Keep the scratch manifest for audit.

## Course-specific sources

Some material lives outside Moodle (shared drives, public code repositories). Treat every such source as read-only: use a fresh read-only clone in scratch, never the student's working clone. Diff ignoring line endings before claiming files differ. Skip binaries and large media unless asked.

## What not to do

- Do not copy source material into `Cheatsheets si sinteze`; reference it by path instead.
- Do not filter out student-posted variants or group variants unless the profile says so; when in doubt, ask once and remember the answer in the student profile.
- Do not touch the student's own code, submitted work or uncommitted changes.
- Do not mark Moodle notifications as read during a sync.
