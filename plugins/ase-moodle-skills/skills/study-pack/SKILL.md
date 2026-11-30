---
name: study-pack
description: Build a verified study pack (synthesis, cheatsheet, glossary, quiz, flashcards and coverage manifest) from course material. Use when the student asks for notes, summaries, cheat sheets, quizzes, flashcards or exam preparation from Moodle materials.
---

# Study pack

Produce deliverables under `<Materie>/Cheatsheets si sinteze/`. Source material is the downloaded course material, never the agent's own notes.

## Fixed layout

```text
Cheatsheets si sinteze/
  README.md                 index, study order, links, remaining gaps
  Sinteza teorie.md         full synthesis, concept map, recap
  Cheatsheet.md             general reference by category
  Glosar.md                 EN -> RO terms, definitions, sources
  Surse si acoperire.md     per-file status + coverage matrix
  Pe saptamani/
    <interval> - cheatsheet.md
    <interval> - quiz.md
    <interval> - flashcards.md
  _vechi/YYYY-MM-DD/        replaced versions
```

## Study order

Sinteză → quiz (**without** looking at the cheatsheet) → cheatsheet → flashcards. The quiz is the primary retrieval practice; the cheatsheet is a reference. Never put quiz answers into the cheatsheet or synthesis.

## Content rules

- Every claim cites `file + page/slide/line`. `[exact]` only for wording identical to the source; `[inferat]` for deductions; `(din afara materialelor)` for anything not in the sources. A citation must support the whole claim.
- Use PDF index numbers, not the printed slide number, when they differ; note the convention in README.
- One fact per flashcard, 15–35 cards per week. Split any card that joins two ideas with "and".
- Quiz section title is exactly `## Răspunsuri` (with diacritics). Distractors come from real misconceptions, not absurd options.
- Distribution target: 15/25/25/20/10/5 across Remember/Understand/Apply/Analyze/Evaluate/Create; shift toward Apply/Analyze for code and calculation subjects.
- Each unit has "Mecanism" and "Contrast"; worked examples first, then a faded final problem. Recap mixes problem types.
- Feynman explanation: at most five sentences, no undefined jargon. Tables (and Mermaid diagrams where useful) beat prose.
- Cheatsheet table columns: "Comandă / cod / formulă / idee / principiu | Ce este și ce face | Exemple | Variante / flags / cazuri | Teorie (sursă)". Extra columns such as Atenție, Când NU, Legat de, Săpt. are allowed. Code blocks name the language; formula variables are explained.

## Verification

1. Solve quizzes blind: write answers before reading any key.
2. Verify every claim against the extracted source text, not against notes.
3. Audit 10% with a fresh sample; error threshold under 5%. Save the verification report.
4. Mechanical checks: placeholders (`TODO`, `???`, `XXX`, `lorem`, `[...]`), links, hashes, `## Răspunsuri` present, question count, card count, UTF-8, corrupted characters.
5. Re-check hashes after any recopy. Report remaining gaps with IDs; "done" never means "no known gaps".

One writer per file. Verification is separate from writing; the verifier does not edit the verified file. Finish with a short report: files created, coverage, gaps, and the exact paths.
