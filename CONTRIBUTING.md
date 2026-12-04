# Contributing to Flow Atelier

Thank you for contributing to Flow Atelier. We build delivery flow telemetry and blame-free coaching systems following the **Open Agent Skills Standard**.

---

## 1. Quality Standards

All pull requests must satisfy these principles:

1. **Zero External Runtime Dependencies:**
   - The core calculation engine and CLI scripts must run strictly using the **Python 3.8+ standard library**.
   - No external pip dependencies required for runtime execution.

2. **Open Agent Skills Standard (`SKILL.md`):**
   - Frontmatter must define `name` (lowercase kebab-case) and a concise, trigger-rich `description`.
   - `SKILL.md` must stay under **500 lines** (target: 120–250 lines) with numbered phases and deterministic stop criteria.

3. **Blame-Free Engineering Philosophy:**
   - Interventions coach systemic delivery flow, bottlenecks, and queuing friction.
   - Never rank individuals by story points or velocity; coach the system, not the person.

4. **Multi-Harness Compatibility:**
   - Workflows must function seamlessly across **Google Antigravity**, **Claude Code**, and **OpenAI Codex**.

---

## 2. Development & Verification Workflow

1. **Fork and Clone:**
   ```bash
   git clone https://github.com/aroucadi/flow-atelier.git
   cd flow-atelier
   ```

2. **Run Test Suites:**
   ```bash
   # Test plugin integration & sidecar lifecycle
   py tests/test_plugin.py

   # Test core flow engine & Jira edge cases
   py skills/flow-radar/tests/test_radar.py
   ```

3. **Validate Plugin Structure:**
   ```bash
   agy plugin validate .
   ```

4. **Submit PR:**
   - Commit with Conventional Commits (`feat:`, `fix:`, `refactor:`, `chore:`).
   - Ensure all automated tests pass before opening a Pull Request.
