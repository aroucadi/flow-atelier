# Contributing to `flow-radar`

We welcome contributions adhering to the **Open Agent Skills Standard**.

## Quality Standards

All pull requests must satisfy these requirements:

1. **Standard `SKILL.md` Format:**
   - Valid YAML frontmatter with `name` (lowercase kebab-case) and concrete `description`.
   - Strictly fewer than 500 lines (recommended: 120–250 lines).
   - No generic persona prompts (`You are an expert...` or `Act as a...`).
   - No hardcoded local machine paths.

2. **Deterministic Verification Scripts (`scripts/`):**
   - Zero external pip dependencies (Python 3 standard library only).
   - Predictable exit codes: `0` (pass), `1` (findings/at-risk), `2` (CLI error).

3. **Blame-Free Coaching Axiom:**
   - Coach the system, never shame individuals.
   - Do not rank individuals by velocity or story points.

4. **Zero Hype:**
   - Avoid buzzwords in documentation and code comments.
