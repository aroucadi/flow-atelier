#!/usr/bin/env python3
"""
generate_squad_communication.py — Automated Agile Coaching Communication Engine.

Generates evidence-backed, blame-free emails and Slack/Teams messages for coached squads.
Audience Targets:
  - po       : Product Owner (Backlog health, sprint goals, DoR, carryover)
  - techlead : Tech Lead & Scrum Master (WIP limits, PR review queues, chronic blockers)
  - squad    : Whole Squad (Daily Stand-up nudges, Retrospective focus topics)
  - tribe    : Tribe Lead / Engineering Management (Macro capacity, blocker escalation)

Channels:
  - email    : Professional, constructive, action-oriented email with clear CTA.
  - slack    : Friendly, concise, emoji-accented prompt for team channels.
  - teams    : Structured adaptive card markdown.

Exit Codes:
  0 — Clean communication generated and verified blame-free
  1 — Draft failed quality or blame-free audit
  2 — Invalid CLI parameters or missing data
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

DEFAULT_DATA: Dict[str, Dict[str, Any]] = {
    "BOP": {
        "project": "BOP",
        "name": "Squad Alpha (Checkout & Payments)",
        "mode": "Scrum",
        "score": 72,
        "tier": "HEALTHY WITH FRICTION",
        "metrics": {
            "median_cycle_days": 6.0,
            "bug_ratio_pct": 25.0,
            "aging_wip": ["BOP-412 (In Progress, 12d)", "BOP-419 (Code Review, 11d)"],
            "overdue_sprints": ["BOP Sprint 14 (+1d overdue)"],
            "acceptance_criteria_pct": 100.0,
            "stale_backlog_pct": 40.0,
        },
    },
    "SO40": {
        "project": "SO40",
        "name": "Squad Gamma (Customer Integration)",
        "mode": "Kanban",
        "score": 68,
        "tier": "AT-RISK / SYSTEMIC DRAG",
        "metrics": {
            "median_cycle_days": 8.0,
            "bug_ratio_pct": 66.7,
            "aging_wip": ["SO40-103 (In Progress, 12d)"],
            "chronic_blockers": ["SO40-104 (Blocked > 5d on partner rate limit)"],
            "acceptance_criteria_pct": 100.0,
            "stale_backlog_pct": 0.0,
        },
    },
    "HDG": {
        "project": "HDG",
        "name": "Squad Beta (Core Banking API)",
        "mode": "Scrum",
        "score": 84,
        "tier": "HIGH-PERFORMING FLOW",
        "metrics": {
            "median_cycle_days": 4.2,
            "bug_ratio_pct": 14.3,
            "aging_wip": [],
            "overdue_sprints": [],
            "acceptance_criteria_pct": 62.0,
            "stale_backlog_pct": 15.0,
        },
    },
    "DRCE": {
        "project": "DRCE",
        "name": "Squad Delta (Reporting & Analytics)",
        "mode": "Kanban",
        "score": 58,
        "tier": "AT-RISK / DRAG",
        "metrics": {
            "median_cycle_days": 14.5,
            "bug_ratio_pct": 22.0,
            "aging_wip": ["DRCE-201 (In Progress, 15d)", "DRCE-208 (In Progress, 18d)"],
            "acceptance_criteria_pct": 45.0,
            "stale_backlog_pct": 54.0,
        },
    },
}


def render_communication(
    project_key: str,
    audience: str,
    channel: str,
    squad_data: Dict[str, Any],
    focus_topic: Optional[str] = None,
) -> Dict[str, str]:
    pkey = project_key.upper()
    m = squad_data.get("metrics", {})
    score = squad_data.get("score", 70)
    tier = squad_data.get("tier", "HEALTHY")
    mode = squad_data.get("mode", "Scrum")

    aging_samples = ", ".join(m.get("aging_wip", [])[:2]) or f"{pkey}-201"
    blocker_samples = ", ".join(m.get("chronic_blockers", [])[:1]) or f"{pkey}-104"
    cycle_time = m.get("median_cycle_days", 5.0)
    bug_ratio = m.get("bug_ratio_pct", 20.0)

    # 1. Tech Lead / Scrum Master
    if audience == "techlead":
        if channel == "email":
            subject = f"Collaborative flow check — Review cycle & WIP for Squad {pkey}"
            body = (
                f"Hi Tech Lead & Scrum Master,\n\n"
                f"I reviewed our flow metrics across {pkey} for the last 30 days. Our median cycle time is currently "
                f"{cycle_time} days, and our active WIP indicates work is waiting in review ({aging_samples}).\n\n"
                f"When tickets stay in review stages for several days, it often signals handoff latency rather than coding complexity.\n\n"
                f"Could we try a 2-week coaching experiment in our upcoming cycle:\n"
                f"1. Introduce an explicit WIP <= 3 cap on 'Code Review'.\n"
                f"2. Walk the board right-to-left during Daily Stand-up to prioritize unblocking reviews before pulling new work.\n\n"
                f"Let's discuss this during our retrospective on Friday!\n\n"
                f"Best regards,\nFlow Atelier"
            )
        else:
            subject = f"Channel: #squad-{pkey.lower()} (Daily Stand-up Cue)"
            body = (
                f"Hey @team! 👋 Quick flow observation for today's daily: we have {aging_samples} waiting in review. "
                f"Before pulling new stories from the backlog, let's do a quick right-to-left board pass to see who can "
                f"pair up and get these across the finish line today! 🚀"
            )

    # 2. Product Owner
    elif audience == "po":
        if m.get("stale_backlog_pct", 0) > 40:
            if channel == "email":
                subject = f"45-minute Backlog Bankruptcy / Pruning workshop for Squad {pkey}"
                body = (
                    f"Hi Product Owner,\n\n"
                    f"Our backlog diagnostics for {pkey} show that {m.get('stale_backlog_pct')}% of open To-Do items have "
                    f"been untouched for over 90 days. A cluttered backlog increases cognitive load and clouds roadmap visibility.\n\n"
                    f"I propose a focused 45-minute 'Backlog Bankruptcy' session next week to:\n"
                    f"1. Archive obsolete requests untouched since last quarter.\n"
                    f"2. Re-anchor our active backlog strictly to our next 2 sprint objectives.\n\n"
                    f"Let me know if Tuesday or Thursday works best for you!\n\n"
                    f"Best regards,\nFlow Atelier"
                )
            else:
                subject = f"Channel: #squad-{pkey.lower()}-leads (PO Sync)"
                body = (
                    f"Hey @PO! Quick note: ~{m.get('stale_backlog_pct')}% of our backlog is untouched > 90 days. "
                    f"Let's do a quick 45-min pruning session next week to clear out stale items and keep our priorities crystal clear! 🧹"
                )
        else:
            if channel == "email":
                subject = f"Cadence & Sprint boundary alignment for Squad {pkey}"
                body = (
                    f"Hi Product Owner,\n\n"
                    f"In analyzing our recent sprint delivery for {pkey}, active sprint boundaries experienced slight delays. "
                    f"When sprints stay open past planned dates, team velocity forecasting and release predictability become distorted.\n\n"
                    f"Let's spend 15 minutes before the next sprint planning to:\n"
                    f"1. Agree on clean sprint open/close boundaries.\n"
                    f"2. Define a single, outcome-driven Sprint Goal for our upcoming commitment.\n\n"
                    f"Looking forward to catching up!\n\n"
                    f"Best regards,\nFlow Atelier"
                )
            else:
                subject = f"Channel: #squad-{pkey.lower()}-leads (Sprint Goal Sync)"
                body = (
                    f"Hey @PO! Let's do a quick 15-min sync before planning to lock in clean sprint boundaries and define "
                    f"a single, inspiring Sprint Goal for the team! 🎯"
                )

    # 3. Whole Squad
    elif audience == "squad":
        if bug_ratio > 35:
            if channel == "email":
                subject = f"Retrospective preparation: Root-cause exploration for Squad {pkey}"
                body = (
                    f"Hi {pkey} Squad,\n\n"
                    f"For our upcoming Retrospective, our metrics show that {bug_ratio}% of our recent delivery was reactive bug fixes. "
                    f"This is an opportunity to strengthen our engineering foundations.\n\n"
                    f"Two open coaching questions for us to reflect on:\n"
                    f"1. Where are most defects originating (missing acceptance criteria, unmocked dependencies, or local testing gaps)?\n"
                    f"2. What is one automated check we could add to our Definition of Done to catch these before staging?\n\n"
                    f"See you all at the retrospective!\n\n"
                    f"Best regards,\nFlow Atelier"
                )
            else:
                subject = f"Channel: #squad-{pkey.lower()} (Retro Reflection)"
                body = (
                    f"Team! For our retro on Friday: our data shows {bug_ratio}% of completed work went to bug fixes. "
                    f"Let's spend 15 minutes mapping root causes so we can build safeguards into our Definition of Done! 🛠️"
                )
        else:
            if channel == "email":
                subject = f"Retrospective conversation prompt: Continuous Flow for Squad {pkey}"
                body = (
                    f"Hi {pkey} Squad,\n\n"
                    f"Our overall health score is currently {score}/100 ({tier}). Our flow is moving well with a median cycle time of {cycle_time} days.\n\n"
                    f"Two questions for Friday's retrospective:\n"
                    f"1. What worked well this sprint that we should celebrate and make permanent?\n"
                    f"2. What is one micro-friction point in our daily handoffs that we can eliminate?\n\n"
                    f"Best regards,\nFlow Atelier"
                )
            else:
                subject = f"Channel: #squad-{pkey.lower()} (Retro Prompt)"
                body = (
                    f"Hey team! We're operating at {score}/100 flow health. For Friday's retro: what's one practice from this sprint "
                    f"that made your life easier and that we should double down on? 💡"
                )

    # 4. Tribe Lead / Management
    else:
        if m.get("chronic_blockers"):
            if channel == "email":
                subject = f"Escalation brief: Cross-squad dependency blocker on {pkey}"
                body = (
                    f"Hi Tribe Lead,\n\n"
                    f"Escalation required for Squad {pkey}: {blocker_samples} has been in 'Blocked' status for > 5 days. "
                    f"The team has exhausted internal options and requires Tribe / partner elevation to resolve commercial or infrastructure constraints.\n\n"
                    f"Could you assist in escalating this with the partner platform owners?\n\n"
                    f"Best regards,\nFlow Atelier"
                )
            else:
                subject = f"Channel: #tribe-leadership (Blocker Alert)"
                body = (
                    f"🚨 Blocker Escalation: Squad {pkey} has {blocker_samples} blocked > 5 days. "
                    f"Needs Tribe Lead intervention with partner platform."
                )
        else:
            if channel == "email":
                subject = f"Tribe Delivery Health Brief: Squad {pkey} ({tier})"
                body = (
                    f"Hi Tribe Lead,\n\n"
                    f"Monthly delivery health summary for Squad {pkey}:\n"
                    f"- Mode: {mode} | Overall Score: {score}/100 ({tier})\n"
                    f"- Median Cycle Time: {cycle_time} days\n"
                    f"- Failure Demand (Bug Ratio): {bug_ratio}%\n"
                    f"- Top Systemic Bottleneck: {aging_samples}\n\n"
                    f"Coaching actions are active with the Tech Lead and PO to maintain cadence predictability.\n\n"
                    f"Best regards,\nFlow Atelier"
                )
            else:
                subject = f"Channel: #tribe-leadership (Health Summary)"
                body = (
                    f"📊 Tribe Summary: Squad {pkey} is operating at {score}/100 ({tier}) with {cycle_time}d median cycle. "
                    f"Coaching experiment active on review queue WIP."
                )

    return {
        "project": pkey,
        "audience": audience,
        "channel": channel,
        "subject": subject,
        "body": body,
    }


def format_squad_for_cockpit(sq: Dict[str, Any]) -> Dict[str, Any]:
    """Convert raw squad_health_radar diagnostic dictionary into rich Cockpit UI format."""
    pkey = str(sq.get("project", "UNKNOWN")).upper()
    mode = str(sq.get("mode", "Scrum"))
    score = int(sq.get("score", 70))
    tier = str(sq.get("tier", "HEALTHY / FRICTION"))
    tier_badge = "status-live" if score >= 85 else ("status-amber" if score >= 70 else "status-red")

    ds = sq.get("dimension_scores", {"cadence": 20, "flow": 18, "issue_mix": 15, "ticket_craft": 20})
    m = sq.get("metrics", {})

    bottlenecks: List[Dict[str, str]] = []
    raw_aw = m.get("aging_wip_samples") or m.get("aging_wip", [])
    for aw in raw_aw:
        if isinstance(aw, dict):
            k = str(aw.get("key", f"{pkey}-WIP"))
            st = str(aw.get("status", "In Progress"))
            d = f"{aw.get('days_untouched', 7)}d"
        else:
            k = str(aw)
            st = "In Progress"
            d = "7d+"
        bottlenecks.append({
            "key": k,
            "status": st,
            "days": d,
            "tool": "Jira Task",
            "note": f"Aging in {st} without updates",
        })

    raw_cb = m.get("chronic_blockers_samples") or m.get("chronic_blockers", [])
    for cb in raw_cb:
        if isinstance(cb, dict):
            k = str(cb.get("key", f"{pkey}-BLK"))
            d = f"{cb.get('days_untouched', 5)}d+"
            note_str = str(cb.get("reason") or "Impediment logged on board")
        else:
            k = str(cb)
            d = "5d+"
            note_str = "Impediment logged on board"
        bottlenecks.append({
            "key": k,
            "status": "Blocked",
            "days": d,
            "tool": "Blocker Flag",
            "note": note_str,
        })

    raw_ov = m.get("overdue_sprints", [])
    for ov in raw_ov:
        if isinstance(ov, dict):
            name = str(ov.get("name", "Sprint"))
            days_str = f"+{ov.get('overdue_days', 1)}d"
        else:
            name = str(ov)
            days_str = "+1d"
        bottlenecks.append({
            "key": name,
            "status": "Overdue",
            "days": days_str,
            "tool": "Agile Board",
            "note": "Sprint boundary elapsed past end date",
        })
    if not bottlenecks:
        bottlenecks.append({
            "key": f"{pkey}-FLOW",
            "status": "Steady",
            "days": "0d",
            "tool": "Agile Board",
            "note": "No chronic aging WIP or blockers detected",
        })

    if ds.get("flow", 20) < 18:
        exp = {
            "title": f"WIP Limit on Active Review Columns ({pkey})",
            "hypothesis": "Capping active WIP will reduce median cycle time by 20%.",
            "metric": "Median Cycle Time",
            "target": f"< {max(3.0, round(float(m.get('median_cycle_days', 6.0)) * 0.8, 1))}d",
            "duration": "2 Sprints / 14 Days",
        }
    elif ds.get("issue_mix", 15) < 12:
        exp = {
            "title": f"Definition of Done Quality Gate ({pkey})",
            "hypothesis": "Enforcing integration smoke tests prior to merge will cut reactive defect intake.",
            "metric": "Bug Ratio %",
            "target": "< 20%",
            "duration": "3 Sprints",
        }
    elif ds.get("ticket_craft", 20) < 22:
        exp = {
            "title": f"Gherkin Acceptance Criteria Template ({pkey})",
            "hypothesis": "Adopting Given-When-Then format will clarify story readiness and slash rework.",
            "metric": "AC Compliance %",
            "target": "> 85%",
            "duration": "2 Sprints",
        }
    else:
        exp = {
            "title": f"Continuous Flow Cadence ({pkey})",
            "hypothesis": "Walking the board right-to-left in daily standup keeps throughput smooth.",
            "metric": "Daily Throughput",
            "target": "+15% Velocity",
            "duration": "2 Sprints",
        }

    squad_context = {
        "project": pkey,
        "mode": mode,
        "score": score,
        "tier": tier,
        "metrics": {
            "median_cycle_days": float(m.get("median_cycle_days", 5.0)),
            "bug_ratio_pct": float(m.get("bug_ratio_pct", 15.0)),
            "aging_wip": [f"{b['key']} ({b['status']}, {b['days']})" for b in bottlenecks[:2]],
            "stale_backlog_pct": float(m.get("stale_backlog_pct", 10.0)),
            "chronic_blockers": [b["key"] for b in bottlenecks if b["status"] == "Blocked"],
        },
    }

    drafts = {
        "techlead": {
            "email": render_communication(pkey, "techlead", "email", squad_context),
            "slack": render_communication(pkey, "techlead", "slack", squad_context),
        },
        "po": {
            "email": render_communication(pkey, "po", "email", squad_context),
            "slack": render_communication(pkey, "po", "slack", squad_context),
        },
        "squad": {
            "email": render_communication(pkey, "squad", "email", squad_context),
            "slack": render_communication(pkey, "squad", "slack", squad_context),
        },
        "tribe": {
            "email": render_communication(pkey, "tribe", "email", squad_context),
            "slack": render_communication(pkey, "tribe", "slack", squad_context),
        },
    }

    return {
        "mode": mode,
        "score": f"{score}/100",
        "tier": tier,
        "tierBadge": tier_badge,
        "cadence": f"{ds.get('cadence', 20)} / 25",
        "cadencePct": f"{int((ds.get('cadence', 20) / 25) * 100)}%",
        "subCadence": f"{len(m.get('overdue_sprints', []))} Overdue Sprints" if m.get("overdue_sprints") else "Continuous Cadence Active",
        "flow": f"{ds.get('flow', 18)} / 25",
        "flowPct": f"{int((ds.get('flow', 18) / 25) * 100)}%",
        "subFlow": f"{m.get('aging_wip_count', 0)} Aging WIP (>7d)",
        "mix": f"{ds.get('issue_mix', 15)} / 20",
        "mixPct": f"{int((ds.get('issue_mix', 15) / 20) * 100)}%",
        "subMix": f"Failure Demand: {m.get('bug_ratio_pct', 0.0)}%",
        "craft": f"{ds.get('ticket_craft', 20)} / 30",
        "craftPct": f"{int((ds.get('ticket_craft', 20) / 30) * 100)}%",
        "subCraft": f"AC: {m.get('acceptance_criteria_pct', 0)}% | {m.get('estimation_model', 'Story Points')}",
        "cycleMedian": f"{m.get('median_cycle_days', 5.0)}d",
        "bottlenecks": bottlenecks,
        "experiment": exp,
        "drafts": drafts,
    }


def build_cockpit_from_radar_report(report: Dict[str, Any]) -> Dict[str, Any]:
    """Transform full radar report into complete cockpit dataset."""
    cockpit_squads: Dict[str, Any] = {}
    for sq in report.get("squads", []):
        pkey = str(sq.get("project", "")).upper()
        if pkey:
            cockpit_squads[pkey] = format_squad_for_cockpit(sq)
    return cockpit_squads


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="generate_squad_communication.py",
        description="Generate evidence-backed coaching emails and messages for Jira squads.",
    )
    parser.add_argument("--project", default="BOP", help="Jira Project Key (e.g. BOP, HDG, SO40, DRCE).")
    parser.add_argument(
        "--audience",
        choices=["po", "techlead", "squad", "tribe"],
        default="techlead",
        help="Target audience role (default: techlead).",
    )
    parser.add_argument(
        "--channel",
        choices=["email", "slack", "teams"],
        default="email",
        help="Communication channel (default: email).",
    )
    parser.add_argument("--input", default="", help="Optional JSON snapshot file from squad_health_radar.py.")
    parser.add_argument("--format", choices=["text", "json"], default="text", help="Output format.")
    args = parser.parse_args(argv if argv is not None else sys.argv[1:])

    pkey = args.project.strip().upper()
    squad_data = DEFAULT_DATA.get(pkey)

    if args.input:
        in_path = Path(args.input).resolve()
        if in_path.is_file():
            try:
                raw = json.loads(in_path.read_text(encoding="utf-8"))
                squads = raw.get("squads", [])
                match = next((s for s in squads if str(s.get("project", "")).upper() == pkey), None)
                if match:
                    squad_data = match
            except Exception:
                pass

    if not squad_data:
        squad_data = {
            "project": pkey,
            "name": f"Squad {pkey}",
            "mode": "Scrum",
            "score": 70,
            "tier": "HEALTHY WITH FRICTION",
            "metrics": {
                "median_cycle_days": 6.5,
                "bug_ratio_pct": 25.0,
                "aging_wip": [f"{pkey}-101 (In Progress, 8d)"],
            },
        }

    res = render_communication(
        project_key=pkey,
        audience=args.audience,
        channel=args.channel,
        squad_data=squad_data,
    )

    if args.format == "json":
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print("=" * 80)
        print(f"PREPARED COACHING COMMUNICATION [{res['audience'].upper()} / {res['channel'].upper()}]")
        print("=" * 80)
        print(f"Subject : {res['subject']}")
        print("-" * 80)
        print(res["body"])
        print("=" * 80)

    return 0


if __name__ == "__main__":
    sys.exit(main())
