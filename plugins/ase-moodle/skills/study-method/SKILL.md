---
name: study-method
description: Operating methodology for multi-step study work — spec-first decisions, one writer per file, independent verification, handoffs and evidence-based reporting. Use for large runs, agent orchestration, or when the student asks how work should be organised.
---

# Working methodology

## Before building

For any large run (more than one subject, many files, or a redesign), write a short `specs/<name>.md` first:

1. Numbered questions, each with a recommendation.
2. Wait for the student's answers.
3. Append a `USER DECISIONS (YYYY-MM-DD HH:MM)` block. Those answers bind the run.

Specs are decisions, not reports. Reports go into `HANDOFF-<date>.md`. Ask content questions once, with clear options; do not re-ask decisions already recorded in the student profile.

## Execution loop

1. Check state first: existing files, manifest, queue, previous handoff.
2. One subject at a time. Within a subject, fan out by week or role, at most four sub-agents at once.
3. One writer per file. A verifier never edits the file it verifies.
4. After verification and hashes, the orchestrator assembles the final folder.
5. Save the verification report before reporting done.

If a sub-agent launch is refused or rate-limited, resume the same agent with a message that first checks what is already saved. Do not retry in a loop or start a duplicate.

## Reporting

Answer first, then evidence. Label every statement:

- **CONFIRMAT** — ran the command/tool and can show real output.
- **NEVERIFICAT** — read or inferred, not executed.
- **NEFĂCUT** — skipped, with the reason.

Use hashes, line citations and actual tool output as evidence. Reassurance is not evidence. Time zone is Europe/Bucharest unless the student says otherwise. Keep answers concise and in the student's preferred language.

## Anti-patterns observed in real runs

- Doing delegated work yourself, then reporting it as verified.
- Two agents writing the same file; a whole section was lost. Archive before overwriting.
- Reporting "done" while known gaps remain unnamed.
- Claiming a PDF slide number from the printed footer instead of the PDF index.
- Treating notes as sources.
- Endless cosmetic rewrites. Fix blockers only, then verify once.

## Handoff format

`HANDOFF-<date>.md` holds the resume point, what is CONFIRMAT / NEVERIFICAT / NEFĂCUT, exact paths, commands that worked, tool traps discovered, and the next single action. Keep `QUEUE.md` states (`RUNNING`, `QUEUED`, `FINISHED`, `HELD`) current.

Model choices are session-specific. Do not assume a universal sub-agent model rule; follow the current session and the student's explicit instruction.
