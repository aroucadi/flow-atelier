---
name: flow-radar
description: Multi-squad Jira and Atlassian Teamwork Graph diagnostics. Evaluates sprint cadence, cycle time, aging WIP, bug ratio, and ticket hygiene to produce blame-free flow insights and retrospective experiments.
---

# Flow Radar — Multi-Squad Jira & Teamwork Graph Diagnostic Skill

Oversees a portfolio of engineering squads in Jira by combining Atlassian Teamwork Graph CLI (Jira, Confluence, Bitbucket) and zero-dependency Python analytics. Replaces manual board clicking and sprint-report checking with an evidence-backed diagnostic pipeline.

**Core Operating Axiom:** Coach the system, never shame individuals. Surface objective flow bottlenecks, cadence slips, and backlog hygiene gaps backed by real Jira, Confluence, and Bitbucket data, translating every finding into a concrete retrospective experiment.

---

## 0. Mandatory Pre-Flight Inspection

Before running diagnostics or generating a coaching report:

1. **Inspect Squad Portfolio Context:**
   - Check the workspace root for `.agents/squad-portfolio.md`.
   - If absent: Scaffold it from this skill's `.agents/squad-portfolio.md` template and confirm target Jira Project Keys / Board IDs (e.g., `BOP`, `HDG`, `SO40`, `DRCE`) and lookback window (default: last **30 days** or **3 sprints**).
2. **Verify Data Access Channels (Hybrid Strategy):**
   - **Cross-Tool Context (Atlassian Teamwork Graph CLI):** Use the installed Teamwork Graph CLI in Antigravity (connected via `/twg-setup`) to pull unified context across **Jira issues**, **Confluence pages** (Retrospectives, Sprint Reviews, DoR/DoD pages), and **Bitbucket PRs** (detecting PR review bottlenecks hiding behind `In Progress` status).
   - **Deterministic Quantitative Engine (`squad_health_radar.py`):** Execute `scripts/squad_health_radar.py` in read-only mode against Jira Cloud REST API v3 + Agile API (via `JIRA_EMAIL`, `JIRA_API_TOKEN`, `JIRA_BASE_URL` env vars) or against an exported JSON snapshot (`--input <file.json>`) to compute exact metrics and the 100-point Squad Health Score.
3. **Load Reference Guides On Demand:**
   - For exact scoring thresholds (zombie sprints, WIP aging, Bug ratio, backlog staleness, 100-pt rubric) -> read `references/flow-coaching-rubric.md`.
   - For Teamwork Graph CLI investigation prompts, JQL queries, and Executive/Squad Coaching Report templates -> read `references/twg-and-jql-recipes.md`.

---

## 1. Four-Phase Agile Coaching Diagnostic Workflow

Execute all four phases in order. Never deliver generic Agile advice without citing real board metrics, sprint dates, and ticket keys.

### Phase 1: Macro Operating Mode & Cadence Audit (Portfolio View)

Inspect how each squad actually operates at the macro level:

1. **Scrum vs. Kanban Detection:**
   - Determine whether the squad runs **Scrum** (time-boxed sprints) or **Kanban** (continuous flow) — or "Scrum-ban" (Scrum board with irregular/unclosed sprints).
2. **Sprint Discipline & Hygiene (Scrum Squads):**
   - **Open/Close Punctuality:** Are sprints started and closed on time, or are there **zombie/overdue sprints** left open past `endDate`?
   - **Sprint Goal Clarity:** Do active and recent sprints have an explicit `goal` defined, or are they empty?
   - **Predictability & Carryover:** What percentage of committed stories spill over from sprint to sprint?
   - **Mid-Sprint Scope Ingestion:** How many unplanned tickets were added after sprint start?
3. **Flow & WIP Discipline (Kanban & Scrum):**
   - Count active **In Progress**, **Code Review**, **UAT**, and **Blocked** tickets relative to team size.
   - Flag **Aging WIP** (tickets in active status $> 7$ days without movement) and **Chronic Blockers** (`Blocked` $> 3$ days).

### Phase 2: Micro Flow, Issue-Type Mix & Backlog Quality Analysis

Execute the deterministic analyzer across target projects:

```bash
python3 scripts/squad_health_radar.py \
  --projects BOP,HDG,SO40 \
  --days 30 \
  --format table
```

*(Or analyze an exported JSON snapshot via `--input squad_export.json --format table`.)*

Inspect four micro-level dimensions:
1. **Cycle Time & Throughput:** Median and P85 duration from creation to resolution, plus weekly throughput.
2. **Issue-Type Mix (`Story` vs. `Bug` vs. `Task` vs. `Sub-task`):**
   - Compute **Failure Demand Ratio** (`Bugs / (Stories + Bugs)`). Flag squads spending $> 30\%$ capacity on reactive defects.
   - Flag squads working mainly on unlinked `Tasks` with zero `Stories` (technical-task silos disconnected from user value).
3. **Backlog Health & Staleness:**
   - Measure total open backlog size and percentage of **stale backlog items** (in `To Do` / `Backlog`, untouched $> 90$ days).
4. **Ticket Craft & Data Hygiene:**
   - Percentage of tickets with **empty or thin descriptions** ($< 80$ characters).
   - Percentage of Stories missing explicit **Acceptance Criteria** (`Given-When-Then` / `Critères d'acceptation`).
   - Percentage of active/sprint Stories missing **Story Points** estimates or **Parent/Epic** links.
   - Count of **breached Due Dates** (`duedate < today` while open) or missing priority.

### Phase 3: Cross-Tool Root-Cause Triangulation (Teamwork Graph CLI)

Numbers in Jira identify symptoms; **Atlassian Teamwork Graph CLI** uncovers the root cause:

1. **Jira <-> Bitbucket PR Correlation:** For aging WIP tickets identified in Phase 2, query Teamwork Graph to inspect linked pull requests. Differentiate active development from pull requests waiting unreviewed in review queues.
2. **Jira <-> Confluence Context:** Query Teamwork Graph for the squad's recent **Retrospective** and **Sprint Review** pages in Confluence. Verify whether recurring delivery blockers (e.g., UAT delays, missing specs) have open retrospective action items.
3. **Cross-Squad Dependency Mapping:** Surface cross-squad blockers (`is blocked by`) requiring escalation at the Tribe / Scrum-of-Scrums level.

### Phase 4: Coaching Report Synthesis & Blame-Free Audit

1. **Produce Two-Tier Coaching Output** (using templates in `references/twg-and-jql-recipes.md`):
   - **Macro Portfolio Radar Table:** Side-by-side 100-point Health Score across all coached squads (`Cadence`, `Flow & WIP`, `Issue Mix`, `Backlog & Ticket Craft`).
   - **Per-Squad Coaching Brief:** Top 3 data-backed observations, ticket keys as evidence, **2–3 open coaching questions** for Retrospective / PO sync, and **1 bounded 2-week experiment**.
2. **Run Coaching Report Auditor (Mandatory Quality Gate):**
   ```bash
   python3 scripts/audit_coaching_report.py reports/coaching-radar.md --format table
   ```
   - Exit code `0`: Evidence-backed, blame-free, actionable report ready to share.
   - Exit code `1`: Missing evidence, developer shaming, or vague recommendations detected.

---

## 2. Strict Anti-Pattern Guardrails

1. **Zero Individual Developer Shaming (Blame-Free System Coaching):**
   - Never rank individual developers by Story Points, ticket count, or velocity. Never write language naming individuals as bottlenecks. Analyze workflow stages, handoffs, and systemic constraints.
2. **Never Confuse Velocity With Value:**
   - Never compare Story Points across different squads (points are relative per team). Compare Flow Efficiency, Cycle Time, Carryover percentage, Bug Ratio, and Hygiene percentage.
3. **Read-Only by Default on Jira / Teamwork Graph:**
   - Never close sprints, edit ticket descriptions, or transition Jira issues automatically during diagnostic audits. Propose concrete changes and request human confirmation before mutating state.
4. **Zero Hardcoded Credentials:**
   - Read Jira API credentials strictly from environment variables (`JIRA_EMAIL`, `JIRA_API_TOKEN`, `JIRA_BASE_URL`) or use the authenticated Teamwork Graph CLI session.

---

## 3. Standard Agent Output Protocol

When invoked, structure the output cleanly as:
1. **Portfolio Health Radar:** Macro table comparing scanned squads (Mode, Sprint Hygiene, Cycle Time, Aging WIP, Bug %, Ticket Quality %, Overall Score `/100`).
2. **Deep-Dive Signals (Per Squad):** Bottlenecks with exact Jira ticket keys and Teamwork Graph (Bitbucket PR / Confluence) root-cause context.
3. **Actionable Coaching Plan:** 2–3 non-judgmental retrospective questions + 1 concrete 2-week experiment per squad.
4. **Audit Gate Proof:** Clean `PASS` (`exit 0`) from `audit_coaching_report.py`.
