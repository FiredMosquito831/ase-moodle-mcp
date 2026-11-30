---
name: student-profile
description: Remember the student's academic context and work preferences without storing secrets. Use at the start of material, study-pack or homework tasks, and when the student states a durable preference.
---

# Student profile

Keep durable context in `~/.ase-moodle/profile.json`. A project override may live at `<project>/.ase-moodle/profile.json`; project fields win over global fields. The profile is local state and is **never** bundled in the repo or committed.

## What may be stored

Only what helps the next session work correctly:

```json
{
  "academic": {
    "study_year": null,
    "semester": null,
    "tip": "",
    "academic_year": ""
  },
  "paths": {
    "download_root": "",
    "voice_sample": ""
  },
  "preferences": {
    "language": "ro",
    "timezone": "Europe/Bucharest",
    "study_order": ["sinteza", "quiz", "cheatsheet", "flashcards"],
    "flashcards_per_week": [15, 35],
    "include_all_group_variants": true,
    "full_homework_solutions": true,
    "show_before_submit": true,
    "materials_policy": "add-only",
    "answer_first": true,
    "evidence_labels": true
  },
  "notes": []
}
```

Leave unknown fields empty or `null`. Do not invent values from filenames.

## Never store

Tokens, passwords, one-time codes, private emails, grades, submission IDs, teacher emails, personal file contents or anything the student did not explicitly ask to remember. The Moodle token stays in Credential Manager; the ASE password exists only in the Google browser window.

## How to use it

1. Read the global profile, then the project override, before syncing materials, building a study pack or preparing homework.
2. Apply preferences silently when they are already recorded. Do not re-ask known decisions.
3. If the student states a new durable preference, propose the exact JSON change, show it, and write it only after consent.
4. Write atomically: temp file → replace, keep a `.bak`, validate JSON afterwards.
5. If global and project values conflict, use the project value and say so when it matters.
6. Explicit instructions in the current conversation always override the profile.

## Examples of durable preferences worth remembering

- Include all posted group variants when studying; do not filter to one group.
- One fact per flashcard, 15–35 cards per week.
- Solved homework is allowed, but show it first and require explicit confirmation before submission.
- Add-only material sync, archive before replacement, zero deletions.
- Concise Romanian answers with evidence labels.
