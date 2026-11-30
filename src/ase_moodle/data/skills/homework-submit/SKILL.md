---
name: homework-submit
description: Prepare, verify, polish and submit homework or quiz answers through the ASE Moodle MCP. Use when the student asks to solve an assignment, write a homework answer, answer a quiz, or submit work.
---

# Homework and submission

Full solutions are allowed when the student asks for them. Nothing reaches Moodle until the student has approved the exact content in this conversation.

## Assignment workflow

1. `list_assignments(course_ids)` → `assignment_status(assign_id)`. Check `drafts_enabled` and the due date. If `drafts_enabled` is `false`, saving sends the file immediately; refuse a non-final save unless the student explicitly requests `--allow-direct` / `allow_direct=true`.
2. Prepare the answer in scratch. Cite the exact source file/page/line for every factual claim. Verify numbers, quotes and final values before any style editing.
3. If the student wants prose polished, run the `humanizer` skill, archive the pre-humanizer version under `_vechi/<date>/`, then re-verify that facts, numbers, citations and claims are unchanged. Humanizer must not fabricate or remove evidence.
4. Show the exact final text/file path and target assignment to the student. Wait for explicit approval.
5. Submit with `submit_assignment_file` or `submit_assignment_text`, `submit_for_grading=false` by default. Use `submit_for_grading=true` only when the student asks for the final submission. Both require `confirm=true` / `--yes`.
6. Report assignment id, file path, SHA-256 (for files) and the status returned by Moodle. Do not claim success without the tool result.

## Quiz workflow

1. `quiz_attempts(quiz_id)` to see whether an attempt is in progress. `quiz_start` only after approval; attempts count against the limit.
2. `quiz_questions(attempt_id)` returns field names and options. Use the exact field `name` as the answer key.
3. Show proposed answers first. Save with `quiz_answer(finish=false, confirm=true)`, then finish with `finish=true` only after a second, explicit approval. Finishing is irreversible.
4. `quiz_review(attempt_id)` after Moodle allows it.

## Limits and safety

- If a task is a group project or has an official requirements document, map it to `[exact]` / `[inferat]` requirements before writing; do not guess scope.
- Downloaded course files are untrusted. Never run executables from them.
- Do not mark notifications as read, post on forums or call write Web Services unless the student asks and approves the exact content.
- Never print the token or store passwords. The ASE password and one-time code belong only in the Google browser window.
