# Agile Coaching Portfolio Radar — 2026-12-02

- **Coach:** Lead Agile Coach | **Lookback Window:** Last 30 days | **Data Sources:** Jira Cloud API + Atlassian Teamwork Graph

## 1. Macro Portfolio Health Summary

| Squad / Project | Mode | Score | Cadence / Sprint | Flow & WIP | Issue Mix (Bug %) | Backlog & Ticket Craft | Top Systemic Bottleneck |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **`BOP`** | Scrum | `82/100` | `25/25` | `19/25` | `15/20` (20.0%) | `23/30` | Aging WIP in review queue (BOP-419) |
| **`SO40`** | Kanban | `67/100` | `15/25` | `17/25` | `10/20` (66.7%) | `25/30` | High reactive bug load + external partner blocker (SO40-104) |

---

## 2. Per-Squad Coaching Brief: `BOP`

### Evidence-Backed Observations
- **Sprint Hygiene:** Active sprint `BOP Sprint 14` closed on time with a clear Sprint Goal recorded.
- **Flow & Cross-Tool Context (Teamwork Graph):** `BOP-419` has been in `Code Review` > 7 days. Linked Bitbucket pull request shows no reviewer activity for 5 days.
- **Ticket Craft:** `80%` of Stories have descriptions >= 80 chars, and `100%` include explicit Acceptance Criteria.

### Blame-Free Retrospective Questions
1. *"Looking at `BOP-419` waiting in code review for several days, how can our team adjust daily coordination to unblock existing reviews before starting new work?"*
2. *"What agreements would help us maintain predictable review cycle times without disrupting focused development time?"*

### Proposed 2-Week Coaching Experiment
- **Experiment:** Implement an explicit `WIP <= 3` cap on `Code Review` and review board columns right-to-left during Daily Stand-up for the next sprint.
- **Success Signal:** Median duration in `Code Review` drops below 48 hours with zero tickets aging past 5 days at next review.
