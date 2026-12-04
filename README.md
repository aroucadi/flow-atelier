<div align="center">
  <img src="assets/logo.svg" alt="Flow Atelier Logo" width="112" height="112"/>
  <h1>Flow Atelier</h1>
  <p><strong>Engineering delivery flow telemetry, systemic bottleneck diagnostics, and blame-free coaching dispatch studio.</strong></p>

  <p>
    <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue.svg?style=flat-square" alt="License"/></a>
    <a href="https://github.com/aroucadi/flow-atelier/releases"><img src="https://img.shields.io/badge/Release-v1.0.0-00f2fe.svg?style=flat-square" alt="Version"/></a>
    <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3.8%2B-3776AB.svg?style=flat-square&logo=python&logoColor=white" alt="Python Version"/></a>
    <a href="https://github.com/aroucadi/flow-radar"><img src="https://img.shields.io/badge/Open_Agent_Skills-Compliant-00c853.svg?style=flat-square" alt="Open Agent Skills"/></a>
  </p>

  <p>
    <a href="#quickstart">Quickstart</a> &bull;
    <a href="#system-architecture">Architecture</a> &bull;
    <a href="#core-capabilities">Capabilities</a> &bull;
    <a href="#cli-diagnostics--usage">CLI Usage</a> &bull;
    <a href="#jira-edge-case-engine">Engine Specs</a> &bull;
    <a href="#contributing">Contributing</a>
  </p>
</div>

---

## Overview

**Flow Atelier** eliminates enterprise card-soup fatigue and developer surveillance paranoia. Rather than tracking individual velocity, it diagnoses systemic queuing friction across multi-squad portfolios, isolates flow bottlenecks using pure statistical percentiles, and generates constructive, blame-free coaching interventions with one-click multi-channel dispatch.

```text
+---------------------------------------------------------------------------------------+
|  FLOW ATELIER // COMMAND STUDIO                             TWG LIVE // SPRINT 08     |
+---------------------------+-----------------------------------+-----------------------+
|  01 // STREAM TELEMETRY   |  02 // SYSTEMIC TOPOLOGY          | 03 // DISPATCH STUDIO |
|  - Cadence Discipline     |  - Velocity vs. Cognitive Load    | - Prepared Email      |
|  - 7-Slot Aging WIP Gauge |  - Concentric Orbital Rings       | - Slack / Teams Ping  |
|  - Failure Demand Bug %   |  - Cyan / Amber / Crimson Nodes   | - 2-Wk Bounded Retro  |
|  - Backlog Craft Hygiene  |  - Selected Vector Readout Bar    | - 1-Click Clipboard   |
|  - Real-Time Blockers     |                                   | - Tone Regenerator    |
+---------------------------+-----------------------------------+-----------------------+
```

---

## Quickstart

### 1-Click Installation (Antigravity Agent Marketplace)

Install directly from the Antigravity Agent Marketplace card:

```markdown
<plugin-card catalog-id="antigravity-plugins-partners/plugin/flow-atelier"></plugin-card>
```

### Multi-Harness Installation

Install into Google Antigravity with a single command:
```bash
agy plugin install https://github.com/aroucadi/flow-atelier
```

<details>
<summary><strong>Alternative Installation for Claude Code, OpenAI Codex, & Gemini CLI</strong></summary>

<br/>

#### Claude Code (Marketplace or Git)
```bash
/plugin marketplace add aroucadi/flow-atelier
```
Or via manual clone:
```bash
git clone https://github.com/aroucadi/flow-atelier.git ~/.claude/plugins/flow-atelier
```

#### OpenAI Codex & Open Agent Skills
```bash
npx skills add aroucadi/flow-atelier
```
Or via manual clone:
```bash
git clone https://github.com/aroucadi/flow-atelier.git ~/.codex/skills/flow-atelier
```

#### Gemini CLI
```bash
gemini extension install https://github.com/aroucadi/flow-atelier
```

</details>

---

## Minimal Runnable Example

Run the zero-dependency CLI diagnostic engine directly from the repository:

```bash
python skills/flow-radar/scripts/squad_health_radar.py --projects BOP,SO40,HDG --days 30 --format table
```

### Immediate Terminal Output

```text
========================================================================================================================
SQUAD DELIVERY FLOW HEALTH RADAR — 30-DAY WINDOW
========================================================================================================================
Squad    Mode     Score    Cadence     Flow (P50/P85)  Failure Demand  Backlog Craft  Top Systemic Bottleneck
---------+--------+--------+-----------+---------------+---------------+--------------+---------------------------------
BOP      Scrum    82/100   25/25       19/25 (4d/8d)   15/20 (18.2%)   23/30 (80%)    Aging WIP in review queue (BOP-419)
SO40     Kanban   68/100   15/25       17/25 (6d/12d)  10/20 (28.5%)   26/30 (92%)    High reactive bug load (SO40-104)
HDG      Scrum    84/100   25/25       21/25 (3d/6d)   18/20 (10.0%)   20/30 (75%)    Nominal flow cadence
========================================================================================================================
Tribe Rollup: 78.0/100 | Active WIP: 8 items | Blocked Items: 1 (SO40-104) | Status: HEALTHY / FRICTION
```

---

## System Architecture

```mermaid
flowchart LR
    subgraph INGESTION["1. Data Ingestion"]
        JIRA["Atlassian Jira Cloud"] --> INTROSPECT["Dynamic Schema Introspection\n(Story Points, Sprint, Flagged)"]
        TWG["Teamwork Graph CLI"] --> CONTEXT["Cross-Artifact Context\n(PRs, Commits, Retros)"]
    end

    subgraph ENGINE["2. Flow Engine"]
        INTROSPECT --> FLOW["Statistical Flow Engine\n(P50 / P85 / P95 Percentiles)"]
        CONTEXT --> FLOW
        FLOW --> TRAPS["Edge-Case Guardians\n- Missing resolutiondate\n- Cumulative Active Time\n- Inward-Only Blockers"]
    end

    subgraph COMMAND_ATELIER["3. Flow Atelier Sidecar"]
        TRAPS --> S1["Stage 01: Telemetry Stream\n(Aging WIP & Failure Demand)"]
        TRAPS --> S2["Stage 02: Tactile Constellation\n(Orbital Celestial Topology)"]
        TRAPS --> S3["Stage 03: Dispatch Studio\n(Email, Slack, 2-Wk Retro)"]
    end

    classDef stage fill:#10131a,stroke:#00f2fe,stroke-width:1px,color:#e0e2eb;
    class S1,S2,S3,FLOW stage;
```

---

## Core Capabilities

### 1. Synchronized 3-Stage Command Atelier
* **Stage 1 (30% &mdash; Telemetry Stream):** 4 continuous delivery flow dimensions with an interactive 7-slot aging WIP timeline gauge and clickable real-time blockers (P0/P1).
* **Stage 2 (38% &mdash; Tactile Constellation):** 2D coordinate vector topology displaying squads as orbital celestial bodies color-coded by delivery health (Cyan: Nominal, Amber: Drag, Crimson: Bottleneck).
* **Stage 3 (32% &mdash; Coaching Dispatch Atelier):** Multi-channel drafting canvas (**Email**, **Slack**, **Retro Prompt**) with highlighted **2-Week Bounded Experiment Cards** and instant clipboard dispatch.

### 2. Executive Flash Brief
* Portfolio Rollup Tribe Delivery Score (e.g. `78.0/100`).
* Cross-squad vital signs grid (Median Cycle Days, Failure Demand Bug %, Overdue Sprints, Stale Backlog %).
* Markdown export table for instant executive reporting.

### 3. Zero-Hardcoded Data & History Hygiene
* Dignified **Empty State Hero** with pulsing orbital scanner when no credentials are configured.
* **Atlassian Jira Cloud Manager:** Configure Jira URL, Email, and API Token (safely masked in the UI).
* **History Audit & Recycle:** Full scan timeline table with a 1-click **"Recycle History & Fresh Start"** purge control.

---

## Jira Edge-Case Engine

The core calculation engine solves 6 classic enterprise Jira API traps:

| Trap | Failure Mode | Flow Atelier Resolution |
| :--- | :--- | :--- |
| **Missing `resolutiondate`** | Misconfigured workflows mark tickets `Done` without setting a resolution screen | Captures changelog transition timestamp into `statusCategory: done` as canonical completion date. |
| **Cancelled Issue Pollution** | Abandoned tickets (`Won't Do`, `Duplicate`) skew cycle times | Strict resolution filtering against configurable excluded sets (`DEFAULT_EXCLUDED_RESOLUTIONS`). |
| **Minified `issuelinks`** | Jira REST API does not include `resolution` inside inward issue link payloads | Evaluates blocker state solely via `inwardIssue.fields.status.statusCategory.key != "done"`. |
| **Directional Blocker Inversion** | Outward `"blocks"` flags the blocker instead of the blocked issue | Checks inward `"is blocked by"` links exclusively + Jira native `Flagged` impediment field. |
| **Percentile Dead Zones** | Arbitrary day limits (e.g. 7d/21d) contradict P50/P85 percentiles | Pure statistical percentiles: Normal ($\le P_{50}$), Drag ($P_{50} \lt t \le P_{85}$), Severe ($P_{85} \lt t \le P_{95}$), Zombie ($t \gt P_{95}$). |
| **Workflow Kickbacks** | Tickets moved `In Progress` &rarr; `Backlog` &rarr; `In Progress` inflate cycle time | Measures **Cumulative Active Intervals** (sums active spells; backlog idle duration is strictly excluded). |

---

## CLI Diagnostics & Usage

### 1. Run Flow Diagnostics
```bash
python skills/flow-radar/scripts/squad_health_radar.py --projects BOP,SO40,HDG --days 30 --format json
```

### 2. Generate Coaching Dispatch
```bash
python scripts/generate_squad_communication.py --project BOP --audience techlead --channel email
```

### 3. Execute Automated Verification
```bash
# Test plugin lifecycle & sidecar server
python tests/test_plugin.py

# Test core flow engine & edge cases (14/14 tests)
python skills/flow-radar/tests/test_radar.py
```

---

## Contributing

We welcome contributions adhering to the **Open Agent Skills Standard**:

1. Fork the repository and create a feature branch (`git checkout -b feat/amazing-feature`).
2. Run test suites to ensure 100% pass rate (`py tests/test_plugin.py`).
3. Commit with Conventional Commits (`git commit -m "feat: add support for GitLab issue links"`).
4. Open a Pull Request. See [CONTRIBUTING.md](CONTRIBUTING.md) for full quality gates.

---

## License

Distributed under the MIT License. See [LICENSE](LICENSE) for details.
