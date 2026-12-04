# Flow Atelier — Agent Instructions (Codex, Claude Code, Antigravity)

Flow Atelier provides cross-squad engineering delivery flow telemetry, systemic bottleneck diagnostics, and blame-free coaching dispatch across Atlassian Jira and Teamwork Graph.

## Available Skills & Tools

### 1. `/flow-radar`
* **Path:** `skills/flow-radar/SKILL.md`
* **Trigger:** When auditing squad velocity, sprint cadence, aging WIP, failure demand bug %, or ticket craft hygiene.
* **CLI Engine:** Run deterministic flow diagnostics via Python 3 standard library:
  ```bash
  python skills/flow-radar/scripts/squad_health_radar.py --projects <KEY1,KEY2> --format table
  ```
* **Coaching Dispatch:** Generate empathetic, non-punitive engineering interventions:
  ```bash
  python skills/flow-radar/scripts/generate_squad_communication.py --project <KEY> --audience techlead --channel email
  ```

## Universal Cross-Harness Standards
* Zero external pip dependencies (strictly Python 3.8+ standard library).
* Non-punitive, blame-free framing (no developer surveillance or individual velocity comparisons).
* Multi-lingual status category support (`new`, `indeterminate`, `done`).
