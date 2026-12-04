# Agile Coaching Quantitative Diagnostic Rubric (100-Point Squad Health Score)

This rubric encodes quantitative thresholds used by `scripts/squad_health_radar.py` to evaluate squad delivery health, cadence discipline, and flow predictability.

---

## 1. Dimension 1 — Macro Cadence & Sprint Hygiene (25 Points)

### For Scrum Squads
| Signal | Healthy (Green) | Watch (Amber) | Critical (Red) | Coaching Interpretation |
| :--- | :---: | :---: | :---: | :--- |
| **Overdue / Zombie Sprints** (Active sprint past `endDate`) | `0` | `1` (by 1–2 days) | `>= 1` (> 2 days overdue) | Sprint boundary discipline broken; burndown and velocity metrics corrupted. |
| **Sprint Goal Defined** | `100%` of active/recent sprints | `50% – 99%` | `< 50%` | Sprint acts as a random bucket of tasks rather than a cohesive team objective. |
| **Sprint Carryover / Spillover** (Open items at sprint close) | `<= 15%` | `16% – 30%` | `> 30%` | Over-commitment, oversized stories, or end-of-sprint testing bottlenecks. |
| **Sprint Length Consistency** | Uniform (e.g., always 14d) | Minor 1–2d variance | Erratic (7d, 21d, 35d) | Irregular cadence disrupts team forecasting and predictability. |

### For Kanban Squads
| Signal | Healthy (Green) | Watch (Amber) | Critical (Red) | Coaching Interpretation |
| :--- | :---: | :---: | :---: | :--- |
| **Weekly Throughput Stability** | Consistent weekly completions | Moderate swings | Zero completions in 14d | Flow stalled or work items are too large; requires smaller vertical slicing. |
| **WIP-to-Throughput Ratio** | Low WIP, steady exits | Growing WIP queue | WIP > 3x weekly throughput | High concurrency reduces throughput (Little's Law violation). |

---

## 2. Dimension 2 — Flow Efficiency, Cycle Time & Aging WIP (25 Points)

| Signal | Healthy (Green) | Watch (Amber) | Critical (Red) | Coaching Interpretation |
| :--- | :---: | :---: | :---: | :--- |
| **Median Resolution / Cycle Time** | `<= 5 days` | `6 – 12 days` | `> 12 days` | Stories are oversized, blocked by external dependencies, or waiting in handoffs. |
| **Aging WIP** (Active tickets untouched `> 7 days`) | `0 – 1` ticket | `2 – 4` tickets | `>= 5` tickets | Silent blockers; inspect linked pull requests in review via Teamwork Graph CLI. |
| **Chronic Blockers** (`Blocked` / `Bloqué` `> 3 days`) | `0` | `1 – 2` | `>= 3` | Blocker escalation path stalled; requires Scrum-of-Scrums or Tribe coordination. |
| **Breached Due Dates** (Open tickets with `duedate < today`) | `0` | `1 – 3` | `>= 4` | Delivery commitments slipping without team or stakeholder communication. |

---

## 3. Dimension 3 — Issue-Type Mix & Demand Balance (20 Points)

Analyze distribution across `Story`, `Bug`, `Task`, `Sub-task`, and `Epic`:

| Signal | Healthy (Green) | Watch (Amber) | Critical (Red) | Coaching Interpretation |
| :--- | :---: | :---: | :---: | :--- |
| **Failure Demand (Bug Ratio)** `Bugs / (Stories + Bugs)` | `<= 20%` | `21% – 35%` | `> 35%` | Technical debt and quality leaks consuming roadmap bandwidth; review DoD/testing. |
| **Value vs. Technical Silo** (`Story` share of non-subtask work) | `>= 40%` | `20% – 39%` | `< 20%` | Squad works primarily on isolated technical tasks with low user-value visibility. |
| **Orphaned Work** (Stories/Tasks without `Parent` / `Epic`) | `<= 15%` | `16% – 35%` | `> 35%` | Daily work disconnected from strategic initiatives and roadmap milestones. |

---

## 4. Dimension 4 — Backlog Health & Ticket Craft Quality (30 Points)

| Signal | Healthy (Green) | Watch (Amber) | Critical (Red) | Coaching Interpretation |
| :--- | :---: | :---: | :---: | :--- |
| **Description Completeness** (Tickets with description `>= 80` chars) | `>= 85%` | `65% – 84%` | `< 65%` | Title-only tickets generate rework, communication delays, and ambiguous scope. |
| **Acceptance Criteria Presence** (Stories with explicit AC / Gherkin) | `>= 80%` | `55% – 79%` | `< 55%` | Insufficient Definition of Ready (DoR); requirements subject to misinterpretation. |
| **Estimation Discipline** (Active/Done Stories with Story Points) | `>= 85%` | `60% – 84%` | `< 60%` | Unestimated scope impairs capacity forecasting and sprint planning accuracy. |
| **Priority Hygiene** (Tickets with explicit non-default Priority) | `>= 85%` | `65% – 84%` | `< 65%` | Uniform priority suggests backlog trade-offs are not actively prioritized. |
| **Stale Backlog Bloat** (Open `To Do` items untouched `> 90 days`) | `<= 20%` | `21% – 40%` | `> 40%` | Backlog accumulation; schedule a focused backlog refinement and pruning session. |

---

## 5. Overall Squad Health Tiers (100 Points)

| Score | Tier | Recommended Agile Coaching Posture |
| :---: | :--- | :--- |
| **85 – 100** | **High-Performing Flow** | Light-touch coaching; focus on flow optimization, engineering practices, and cross-team pattern sharing. |
| **70 – 84** | **Healthy With Friction** | Targeted coaching on 1–2 specific friction points (e.g., PR review queues, AC quality) during retrospectives. |
| **50 – 69** | **At-Risk / Systemic Drag** | Active coaching intervention: facilitate DoR/DoD reset, WIP limits workshop, or backlog refinement sessions. |
| **0 – 49** | **Critical Dysfunction** | Structural realignment with Tech Lead, PO, and Engineering Manager (cadence reset, zombie sprint cleanup, blocker escalation). |
