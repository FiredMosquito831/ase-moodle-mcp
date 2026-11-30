# Humanizer — source and license

This skill is vendored from [blader/humanizer](https://github.com/blader/humanizer) so it works offline inside `ase-moodle-mcp`.

- Upstream: https://github.com/blader/humanizer
- Vendored commit: `a32f24407364c74c812b43c15926d638bee1e072` (2026-11-19)
- Upstream version: `4.0.0`
- License: MIT — see [LICENSE](LICENSE). Copyright (c) 2025 Siqi Chen.

`SKILL.md`, `LICENSE`, `reference/README.md` and `reference/CHANGELOG.md` are copies of the upstream files with identical content; line endings were normalized to LF for cross-platform packaging. The skill loader only needs `SKILL.md`.

Humanizer edits prose so it reads like the writer without changing the facts. On this project it is used after facts have been verified, before a homework answer or document is shown to the student for approval. It does not bypass AI detectors and must not change numbers, quotes, citations or claims.
