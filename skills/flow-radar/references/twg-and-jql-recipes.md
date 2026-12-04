# Atlassian Teamwork Graph CLI & Jira Coaching Report Recipes

Recipes for Phase 1–4 to correlate Atlassian Teamwork Graph CLI context across Jira, Confluence, and Bitbucket with deterministic Jira analytics.

---

## 1. Atlassian Teamwork Graph CLI Cross-Tool Prompts

When `squad_health_radar.py` highlights a flow anomaly, use Teamwork Graph CLI to inspect cross-tool context:

1. **Investigate Aging WIP via Bitbucket PRs:**
   > *"Using Atlassian Teamwork Graph, inspect Jira issues `BOP-412`, `BOP-419`, and `HDG-208` along with their linked Bitbucket pull requests. Check whether each ticket is actively in development, awaiting PR review, or blocked by CI failure."*
2. **Correlate Flow Bottlenecks With Confluence Retrospectives:**
   > *"Search Confluence via Teamwork Graph for the last 2 Retrospective notes of Squad `<Name>`. Cross-reference recorded action items against current Jira blockers and high carryover rate."*
3. **Audit Sprint Review & Strategic Alignment:**
   > *"Retrieve recent Sprint Review notes in Confluence for `<Project>` and compare completed Jira Stories in Sprint `<Sprint Name>` against the stated Sprint Goal."*
4. **Surface Cross-Squad Dependencies:**
   > *"Map Jira issues in `<Project>` with status `Blocked` or `is blocked by` links, and list external teams owning blocking items."*

---

## 2. JQL Diagnostic Recipes (Manual Drill-Down)

```jql
-- 1. Aging WIP: Active tickets untouched > 7 days
project = "<KEY>" AND statusCategory = "In Progress" AND updated < -7d ORDER BY updated ASC

-- 2. Breached Due Dates on Open Work
project = "<KEY>" AND statusCategory != Done AND duedate < now() ORDER BY duedate ASC

-- 3. Title-Only Stories in Active Sprint (Empty Description)
project = "<KEY>" AND issuetype IN (Story, "User Story") AND sprint in openSprints() AND description IS EMPTY

-- 4. Stale Backlog (Untouched > 90 days in To Do)
project = "<KEY>" AND statusCategory = "To Do" AND updated < -90d ORDER BY updated ASC

-- 5. Unestimated Stories in Active Sprint
project = "<KEY>" AND issuetype IN (Story, "User Story") AND sprint in openSprints() AND "Story point estimate" IS EMPTY
```

---

## 3. Coaching Report Template (`reports/coaching-radar-<YYYY-MM-DD>.md`)

```markdown
# Agile Coaching Portfolio Radar — [YYYY-MM-DD]

- **Coach:** [Name] | **Lookback Window:** Last [30] days | **Data Sources:** Jira Cloud API + Atlassian Teamwork Graph (Confluence & Bitbucket)

## 1. Macro Portfolio Health Summary

| Squad / Project | Mode | Score | Cadence / Sprint | Flow & WIP | Issue Mix (Bug %) | Backlog & Ticket Craft | Top Systemic Bottleneck |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **`[KEY-1]`** | Scrum | `82/100` | `21/25` | `19/25` | `18/20` (14%) | `24/30` | PR review queue aging (4d median) |
| **`[KEY-2]`** | Kanban | `64/100` | `18/25` | `14/25` | `12/20` (38%) | `20/30` | High reactive bug load + 46% stale backlog |

---

## 2. Per-Squad Coaching Brief: `[KEY-1]`

### Evidence-Backed Observations
- **Sprint Hygiene:** Active sprint `Sprint 14` is `3 days overdue` past planned end date (`2026-11-29`) with no Sprint Goal set.
- **Flow & Cross-Tool Context (Teamwork Graph):** 3 tickets (`KEY-102`, `KEY-108`, `KEY-115`) in `Code Review` > 7 days; linked Bitbucket PRs show no reviewer comments for 5+ days.
- **Ticket Craft:** `72%` of Stories have descriptions >= 80 chars, and `58%` include explicit Acceptance Criteria.

### Blame-Free Retrospective Questions
1. *"What factors contributed to the delay in closing Sprint 14, and how can we support predictable sprint boundaries?"*
2. *"Given that `KEY-102` and `KEY-108` have been waiting in review for several days, how can our daily sync prioritize unblocking code reviews before starting new tickets?"*

### Proposed 2-Week Coaching Experiment
- **Experiment:** Introduce a `WIP <= 3` cap on `Code Review` and review board columns right-to-left during Daily Stand-up for the next sprint.
- **Success Signal:** Median duration in `Code Review` drops below `48 hours` with zero overdue sprints at the next review.
```
