# `flow-radar` — Open Agent Skills Bundle

Automated Agile Coaching diagnostics across a portfolio of Jira squads (Scrum and Kanban) by combining Atlassian Teamwork Graph CLI and deterministic flow analytics across Google Antigravity, Claude Code, Gemini CLI, Cursor, Windsurf, and Codex.

[![Visual Proof](assets/banner-dark.svg)](demo.tape)

---

## 60-Second Installation

Clone directly into your harness skill directory:

```bash
# Google Antigravity & Gemini CLI
git clone https://github.com/roucadi/flow-radar.git ~/.gemini/config/skills/flow-radar

# Claude Code
git clone https://github.com/roucadi/flow-radar.git ~/.claude/skills/flow-radar

# Cursor & Windsurf (Workspace-Level)
git clone https://github.com/roucadi/flow-radar.git .agents/skills/flow-radar
```

---

## Trigger-to-Output Matrix

| User Intent | Activated Workflow | Deterministic Artifact & Verification |
| :--- | :--- | :--- |
| *"Audit sprint hygiene and flow across our Jira squads"* | Phase 1 & 2: Macro cadence audit + micro flow analysis | `squad_health_radar.py --days 30 --format table`<br>Exit code `0` (or `1` if at-risk) |
| *"Why are tickets aging in In Progress for Squad BOP?"* | Phase 3: Cross-tool root-cause analysis via Teamwork Graph | Jira <-> Bitbucket PR review queue correlation<br>Confluence Retrospective check |
| *"Generate an Agile Coaching report for our monthly review"* | Phase 4: Two-tier coaching brief synthesis & blame-free audit | `audit_coaching_report.py reports/radar.md`<br>Exit code `0` |
| *"Check backlog bloat and acceptance criteria coverage"* | Phase 2: Backlog staleness & ticket craft diagnostics | `squad_health_radar.py --format json`<br>100-point Health Score breakdown |

---

## Architecture & Verification Engine

```text
flow-radar/
├── SKILL.md                                # Core skill definition (< 500 lines, YAML frontmatter, 4 phases)
├── references/
│   ├── flow-coaching-rubric.md            # Quantitative thresholds: Cadence (25), Flow (25), Mix (20), Craft (30)
│   └── twg-and-jql-recipes.md              # Teamwork Graph investigation recipes & Coaching Report templates
├── scripts/
│   ├── squad_health_radar.py               # Zero-dep Python stdlib: Jira Cloud API + snapshot analyzer
│   └── audit_coaching_report.py            # Zero-dep Python stdlib: Blame-free report auditor
├── .agents/
│   └── squad-portfolio.md                  # Reusable portfolio context template for coached squads
└── assets/
    └── banner-dark.svg                     # Visual architecture banner
```

### Deterministic Quality Gates

1. **Deterministic Diagnostic Scoring:**
   ```bash
   python3 scripts/squad_health_radar.py --input fixtures/sample_squad_snapshot.json --format table
   ```
2. **Blame-Free Coaching Audit:**
   ```bash
   python3 scripts/audit_coaching_report.py fixtures/sample_coaching_report.md --format table
   ```

---

## Multi-Harness Compatibility

This bundle complies with the **Open Agent Skills Standard** (`SKILL.md`):

- **Google Antigravity**: Supported natively via `~/.gemini/config/skills/flow-radar`
- **Gemini CLI**: Supported natively via `~/.gemini/config/skills/flow-radar`
- **Claude Code**: Supported via `~/.claude/skills/flow-radar`
- **Cursor**: Supported via `.agents/skills/flow-radar`
- **Windsurf**: Supported via `.agents/skills/flow-radar`
- **Codex**: Supported via workspace skill symlink

---

## Contributing & License

Contributions are welcome under the terms of the [MIT License](LICENSE). Refer to [CONTRIBUTING.md](CONTRIBUTING.md) for quality criteria.
