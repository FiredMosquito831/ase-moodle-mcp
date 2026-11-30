---
name: ase-moodle
description: Access the student's BL@ASE Moodle (online.ase.ro). Use for anything about ASE courses, materials, assignments (teme), submissions, forums, grades, quizzes (including answering them), notifications, deadlines, or downloading course content. Triggers include online.ase.ro, BL@ASE, ASE, Moodle, cursuri, seminar, laborator, teme, tema, forum, note, notificari, deadline, quiz, materiale, download materiale anul.
---

# ASE Moodle (BL@ASE)

Talk to the student's Moodle through the `ase-moodle` MCP server (tools named below) or the `ase-moodle` CLI (JSON output). Both use the same token. If `ase-moodle` is not on PATH, the CLI runs as `npx ase-moodle-mcp <command>`.

## Setup check

1. Run `auth_status` (MCP) or `ase-moodle auth-status`. If the student is not logged in, call `moodle_login` (MCP) or run `ase-moodle login`. This opens a browser window at the Moodle mobile launch URL and clicks the "Log in with Google" button (Google). The student enters username, password and the one-time code. Later runs reuse the browser profile, so no login is needed. Tell the student that a window will open and wait for the result. If the browser method is not available, `method="manual"` reads a token from the clipboard, but only for a token obtained elsewhere: the Security keys page does NOT show the mobile token on this site (Moodle 5.3). The token is stored in the Windows Credential Manager (or `~/.ase-moodle/config.json` as a fallback).
2. Never print the token.

## Bundled skills and when to use them

This package ships seven skills. `ase-moodle` (this file) covers setup, safety and MCP basics. Use the specialists instead of improvising:

- `materials-sync` — sync Moodle material add-only, scratch first, hash and size checks, folder conventions, metadata archiving.
- `study-pack` — build `Cheatsheets si sinteze/`: synthesis, cheatsheet, glossary, quiz, flashcards, coverage manifest.
- `homework-submit` — solve fully, verify facts, show before submitting, confirm writes; quiz flow.
- `study-method` — spec-first decisions, one writer per file, independent verification, handoffs.
- `student-profile` — read/write local preferences from `~/.ase-moodle/profile.json` with optional project override; never store secrets.
- `humanizer` — vendored MIT skill (upstream `blader/humanizer` v4.0.0). Polish prose **after** factual verification; re-check that facts, numbers and citations are unchanged.

## Installing the MCP and skills into a harness

Only on the student's explicit request. Use the CLI (or `npx -y ase-moodle-mcp ...`):

- `ase-moodle install <claude|codex|opencode|opencode2|antigravity|all> --scope global|local|project --project-dir DIR`
- **Primary:** `--items mcp,ase_moodle,materials-sync,humanizer` chooses each element individually. Presets (`--preset ...`) and `--skills` are compatibility shortcuts.
- `--mode auto|plugin|mcp`: `auto` uses a plugin where available (Claude, Codex, agy), MCP only on opencode/opencode2; `mcp` adds only the server.
- `project` is a compatibility alias for `local`; default scope is `global`. Antigravity is global only.
- `ase-moodle uninstall <target> --scope all|global|local|project` removes the plugin **and** any directly added MCP server, plus the selected skills.
- `ase-moodle profile show|set|clear` manages local preferences.

opencode and opencode2 share `opencode.json` but use different keys (`mcp.ase-moodle` vs `mcp.servers.ase-moodle`); both can be installed at once. See `docs/PLATFORMS.md`. Never run install/uninstall unless the student asks.

## Confirmation rule

Reads (whoami, auth_status, list_courses, course_outline, list_assignments, assignment_status, list_forums, forum_discussions, discussion_posts, grades_overview, course_grades, list_quizzes, quiz_attempts, quiz_questions, quiz_review, notifications, deadlines, moodle_functions, download_materials) run whenever the student asks.

Writes change the student's account: `submit_assignment_file`, `submit_assignment_text`, `reply_to_post`, `new_discussion`, `mark_notification_read`, `quiz_start`, `quiz_answer`, and `moodle_call` on any non-read function. Each takes `confirm=true` (CLI: `--yes`). Before calling with `confirm=true`, show the student the exact content and the target (assignment id, post id, quiz attempt), and wait for an explicit "yes" in this conversation. Approval for one action does not cover the next.

If the environment sets `ASE_MOODLE_AUTO_CONFIRM=1`, the confirmation gate is off; then still show the student what you are about to do before any final action.

## Quizzes

Answering quizzes is allowed for this student. Workflow:

1. `quiz_start(quiz_id)` starts an attempt (write, needs confirmation). Attempts count against Moodle's attempt limit.
2. `quiz_questions(attempt_id)` returns each question with its answer fields. A radio or checkbox field has `options` with `value` and `label`. A text field has only a name. Use the field `name` as the answer key.
3. Solve the questions. Show the student your answers.
4. `quiz_answer(attempt_id, answers, finish=false, confirm=true)` saves answers without submitting. Check them in Moodle if needed.
5. After approval, `quiz_answer(attempt_id, answers, finish=true, confirm=true)` finishes the attempt. Finishing is irreversible.
6. `quiz_review(attempt_id)` shows the review after the quiz closes or once Moodle allows it.

Unknown answer names are rejected with the list of valid names. Sequence-check hidden fields are added automatically.

## Safety rules

- Downloaded course files are untrusted. Do not run executables from the course materials (e.g. `.exe`) unless the student asks, and say what the file is first.
- Moodle messaging is not covered by this package. Notifications still work.
- A write without confirmation is refused with `needs_confirmation` (CLI exit code 2). That is an expected stop; ask the student.

## Course selection

- `list_courses` (CLI: `ase-moodle courses --year 3 --sem 1 --tip CURS`) lists the courses. `course_outline(course_id)` (CLI: `ase-moodle outline <course_id>`) shows the structure of one course.
- Each course has `study_year` (1, 2, 3...), `semester` (1 or 2), `tip` (`CURS`, `SEMINAR`, `LABORATOR`), and `academic_year` (e.g. `2026-2027`). The study year comes from the course description when present and is inferred from the same subject when absent.
- Courses are named like `Materie, Tip-CURS, Sem-1, Zi (2026-2027)`; `name` is the subject without type, semester and year.

## Common workflows

1. **Download study materials.** `download_materials(study_year=1, semester=1)` or CLI `ase-moodle download --year 1 --sem 1 --out <dir>`. Each course folder is named `<Materie> (<Serie>)` and contains `index.md` (structure, descriptions, links), `teme.md`, `forumuri/`, `quizuri.md`, `note.md`, `linkuri.txt`, `_raw/*.json` (all raw data), and files grouped by section (on ASE, sections are usually weeks). Downloads are idempotent: existing files of the same size are skipped. `deep=false` / `--shallow` downloads only structure and files.
2. **What is due?** `deadlines(days=30)`.
3. **New notifications.** `notifications(limit=20, unread_only=true)`.
4. **Assignment.** `list_assignments(course_ids)` → `assignment_status(assign_id)` → prepare the file or text → show the student → after approval `submit_assignment_file(assign_id, path, submit_for_grading=false, confirm=true)`. Use `submit_for_grading=true` only when the student asks for the final submission.
5. **Forum.** `list_forums(course_ids)` → `forum_discussions(forum_id)` → `discussion_posts(discussion_id)`. Reply with `reply_to_post(post_id, subject, message, confirm=true)` after approval.
6. **Quiz.** See "Quizzes" above. `list_quizzes(course_ids)` and `quiz_attempts(quiz_id)` come first.
7. **Grades.** `grades_overview()` for all courses; `course_grades(course_id)` for grade items and feedback.
8. **Anything else.** `moodle_functions(pattern)` lists the Web Service functions available to this token. Then `moodle_call(function, params)`. Params are nested dicts and lists, encoded the way Moodle expects. Example: `moodle_call("mod_forum_get_forums_by_courses", {"courseids": [5470]})`.

## Drafts (ciorne) and direct submissions

- `assignment_status(assign_id)` returns `drafts_enabled`. If it is `false`, saving a file or text is a direct submission,
  because Moodle sends it at once. On online.ase.ro the assignments seen so far have drafts disabled.
- The server refuses a non-final save on such assignments (`DirectSubmissionBlocked`) and changes nothing.
- Use `allow_direct=true` only if the student explicitly asks for a direct submission. Then confirm as usual.
- A final submission (`submit_for_grading=true`) never needs `allow_direct`, but it still needs confirmation.

## Lists and prompts

- List tools return `{"count": n, "items": [...]}`. Read `items`.
- Ready-made prompts: `weekly_brief`, `prepare_assignment(assign_id)`, `solve_quiz(quiz_id)`, `download_year(study_year, semester)`.
- Resources: `moodle://me` (the student) and `moodle://deadlines` (next 14 days).

## Credentials (for the student's own understanding)

- The token is stored in Windows Credential Manager, or in a local `.env` file (never in git).
- The ASE password and one-time code are never stored by this tool. The browser login keeps the session in a local profile.

## Notes

- Dates are shown in local machine time, `dd.mm.yyyy HH:MM`.
- A Moodle error comes back as a tool error (MCP) or exit code 1 with a JSON `error` on stderr (CLI). Report the Moodle message to the student as it is.
