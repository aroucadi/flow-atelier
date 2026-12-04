# Agile Coach Squad Portfolio Context (`.agents/squad-portfolio.md`)

> Drop this file into `.agents/squad-portfolio.md` in your Agile Coaching workspace. `flow-radar` inspects this file to scope multi-squad Jira scans and Atlassian Teamwork Graph queries.

---

## 1. Coaching Scope & Data Sources

- **Agile Coach:** `[Your Name]`
- **Organization / Tribe:** `[e.g., Engineering Tribe / Digital Center]`
- **Jira Cloud Instance:** `https://your-domain.atlassian.net`
- **Atlassian Teamwork Graph CLI:** Enabled (`/twg-setup` in Antigravity)
- **Default Lookback Window:** `30 days` (or last `3 sprints`)

---

## 2. Coached Squads Directory

| Squad Name | Jira Project Key | Operating Mode (`Scrum` / `Kanban`) | Target Sprint Cadence | Confluence Space (Retros / Reviews) | Current Coaching Focus |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `[Squad Alpha]` | `BOP` | `Scrum` | `14 days` | `[SPACE_KEY]` | `[Sprint close discipline & PR review WIP]` |
| `[Squad Beta]` | `HDG` | `Scrum` | `14 days` | `[SPACE_KEY]` | `[Acceptance criteria & DoR quality]` |
| `[Squad Gamma]` | `SO40` | `Kanban` | `Continuous` | `[SPACE_KEY]` | `[Reducing reactive Bug ratio below 20%]` |
| `[Squad Delta]` | `DRCE` | `Kanban` | `Continuous` | `[SPACE_KEY]` | `[Pruning stale backlog > 90 days]` |

---

## 3. Coaching Review Rhythm

- **Weekly Flow Check:** Run `python3 scripts/squad_health_radar.py --projects BOP,HDG,SO40,DRCE --days 30`
- **Bi-Weekly Deep Dive:** Correlate top Aging WIP tickets with Bitbucket PRs & Confluence Retrospectives via **Teamwork Graph CLI**
- **Monthly Tribe Radar:** Export clean portfolio summary after passing `python3 scripts/audit_coaching_report.py` (`exit 0`)
