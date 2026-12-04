#!/usr/bin/env python3
"""
test_radar.py — Deterministic verification suite for flow-radar.
"""

import json
import subprocess
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = ROOT_DIR / "scripts"
FIXTURES_DIR = ROOT_DIR / "fixtures"


def test_squad_health_radar_json():
    """Verify squad_health_radar.py executes on sample snapshot with valid JSON output."""
    cmd = [
        sys.executable,
        str(SCRIPTS_DIR / "squad_health_radar.py"),
        "--input",
        str(FIXTURES_DIR / "sample_squad_snapshot.json"),
        "--format",
        "json",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    assert proc.returncode in (0, 1), f"Unexpected return code: {proc.returncode}, stderr: {proc.stderr}"
    data = json.loads(proc.stdout)
    assert "squads" in data, "Missing 'squads' in JSON output"
    assert len(data["squads"]) == 2, f"Expected 2 squads, got {len(data['squads'])}"

    bop = next(s for s in data["squads"] if s["project"] == "BOP")
    assert bop["mode"] == "Scrum"
    assert bop["score"] >= 70, f"Expected BOP score >= 70, got {bop['score']}"
    assert "cadence" in bop["dimension_scores"]

    so40 = next(s for s in data["squads"] if s["project"] == "SO40")
    assert so40["mode"] == "Kanban"
    assert so40["score"] > 50, f"Expected SO40 score > 50, got {so40['score']}"
    print("PASS: test_squad_health_radar_json")


def test_squad_health_radar_table():
    """Verify table rendering produces expected columns and rows."""
    cmd = [
        sys.executable,
        str(SCRIPTS_DIR / "squad_health_radar.py"),
        "--input",
        str(FIXTURES_DIR / "sample_squad_snapshot.json"),
        "--format",
        "table",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    assert proc.returncode in (0, 1)
    assert "FLOW RADAR" in proc.stdout
    assert "BOP" in proc.stdout
    assert "SO40" in proc.stdout
    assert "PER-SQUAD COACHING SIGNALS" in proc.stdout
    print("PASS: test_squad_health_radar_table")


def test_audit_coaching_report_clean():
    """Verify clean coaching report passes with exit code 0."""
    cmd = [
        sys.executable,
        str(SCRIPTS_DIR / "audit_coaching_report.py"),
        str(FIXTURES_DIR / "sample_coaching_report.md"),
        "--format",
        "json",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    assert proc.returncode == 0, f"Expected exit code 0, got {proc.returncode}, stderr: {proc.stderr}"
    data = json.loads(proc.stdout)
    assert data["status"] == "CLEAN", f"Expected CLEAN, got {data['status']}"
    assert data["total_findings"] == 0
    print("PASS: test_audit_coaching_report_clean")


def test_audit_coaching_report_catches_blame():
    """Verify auditor detects toxic blame phrasing and exits with code 1."""
    toxic_report = FIXTURES_DIR / "temp_toxic_report.md"
    try:
        toxic_report.write_text(
            "# Report\nBOP-101 was slow. The underperforming developer is the fault of John. 50% 12 days 82/100. Why? experiment",
            encoding="utf-8",
        )
        cmd = [
            sys.executable,
            str(SCRIPTS_DIR / "audit_coaching_report.py"),
            str(toxic_report),
            "--format",
            "json",
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
        assert proc.returncode == 1, f"Expected exit code 1 for blame report, got {proc.returncode}"
        data = json.loads(proc.stdout)
        assert any(f["rule"] == "BF-001" for f in data["findings"]), "Failed to catch BF-001 rule violation"
        print("PASS: test_audit_coaching_report_catches_blame")
    finally:
        if toxic_report.exists():
            toxic_report.unlink()


def test_multilingual_and_custom_workflows():
    """Verify engine handles French/multilingual statuses and issue types accurately."""
    sys.path.insert(0, str(SCRIPTS_DIR))
    from squad_health_radar import analyze_squad

    french_issues = [
        {
            "key": "PAY-1",
            "fields": {
                "summary": "Mise en place de l'API de virement instantané SEPA",
                "issuetype": {"name": "Récit", "subtask": False},
                "status": {"name": "Terminé", "statusCategory": {"key": "done", "name": "Terminé"}},
                "created": "2026-11-01T08:00:00.000Z",
                "resolutiondate": "2026-11-05T17:00:00.000Z",
                "description": "Critères d'acceptation: Étant donné un compte émetteur approvisionné...",
                "customfield_10016": 5,
            },
        },
        {
            "key": "PAY-2",
            "fields": {
                "summary": "Anomalie d'arrondi sur calcul des frais de change",
                "issuetype": {"name": "Anomalie", "subtask": False},
                "status": {"name": "Terminé", "statusCategory": {"key": "done", "name": "Terminé"}},
                "created": "2026-11-10T10:00:00.000Z",
                "resolutiondate": "2026-11-12T12:00:00.000Z",
                "description": "Erreur de troncature sur les devises à 3 décimales.",
            },
        },
        {
            "key": "PAY-3",
            "fields": {
                "summary": "Écriture des tests d'intégration unitaires",
                "issuetype": {"name": "Sous-tâche", "subtask": True},
                "status": {"name": "Terminé", "statusCategory": {"key": "done"}},
                "created": "2026-11-02T10:00:00.000Z",
                "resolutiondate": "2026-11-04T12:00:00.000Z",
                "description": "Tests mocks Wiremock.",
            },
        },
    ]

    res = analyze_squad("PAY", "Scrum", [], french_issues, days=30)
    m = res["metrics"]
    assert m["done_in_window"] == 2, f"Expected 2 done deliverables, got {m['done_in_window']}"
    assert m["defect_count"] == 1, f"Expected 1 defect, got {m['defect_count']}"
    assert m["bug_ratio_pct"] == 50.0, f"Expected 50% bug ratio, got {m['bug_ratio_pct']}"
    print("PASS: test_multilingual_and_custom_workflows")


def test_task_only_failure_demand_denominator():
    """Verify squads with Tasks and Defects (0 Stories) do NOT receive 100% bug ratio."""
    sys.path.insert(0, str(SCRIPTS_DIR))
    from squad_health_radar import analyze_squad

    devops_issues = [
        {
            "key": "OPS-1",
            "fields": {
                "summary": "Provision Kafka cluster with Strimzi operator",
                "issuetype": {"name": "Task", "subtask": False},
                "status": {"name": "Done", "statusCategory": {"key": "done"}},
                "created": "2026-11-01T08:00:00.000Z",
                "resolutiondate": "2026-11-04T17:00:00.000Z",
                "description": "Production terraform configuration for event broker.",
            },
        },
        {
            "key": "OPS-2",
            "fields": {
                "summary": "Setup Datadog synthetic monitors for ingress",
                "issuetype": {"name": "Task", "subtask": False},
                "status": {"name": "Done", "statusCategory": {"key": "done"}},
                "created": "2026-11-02T08:00:00.000Z",
                "resolutiondate": "2026-11-05T17:00:00.000Z",
                "description": "Alert routing to pagerduty on 5xx spike.",
            },
        },
        {
            "key": "OPS-3",
            "fields": {
                "summary": "Crashloop on vault agent sidecar after secret rotation",
                "issuetype": {"name": "Incident", "subtask": False},
                "status": {"name": "Done", "statusCategory": {"key": "done"}},
                "created": "2026-11-10T08:00:00.000Z",
                "resolutiondate": "2026-11-10T12:00:00.000Z",
                "description": "Race condition on token refresh hook.",
            },
        },
    ]

    res = analyze_squad("OPS", "Kanban", [], devops_issues, days=30)
    m = res["metrics"]
    # 1 Incident / (2 Tasks + 1 Incident) = 33.3%, NOT 100%!
    assert m["bug_ratio_pct"] == 33.3, f"Expected 33.3% bug ratio, got {m['bug_ratio_pct']}"
    print("PASS: test_task_only_failure_demand_denominator")


def test_kanban_no_estimates_exemption():
    """Verify Kanban / #NoEstimates teams are not penalized for 0 story points."""
    sys.path.insert(0, str(SCRIPTS_DIR))
    from squad_health_radar import analyze_squad

    kanban_issues = [
        {
            "key": "KAN-1",
            "fields": {
                "summary": "Customer self-service portal password reset",
                "issuetype": {"name": "Story", "subtask": False},
                "status": {"name": "Done", "statusCategory": {"key": "done"}},
                "created": "2026-11-01T08:00:00.000Z",
                "resolutiondate": "2026-11-03T17:00:00.000Z",
                "description": "As a user I want password reset link.\nAcceptance Criteria: Given expired link When clicked Then show re-request prompt.",
                "priority": {"name": "High"},
                # No story points field
            },
        },
    ]

    res = analyze_squad("KAN", "Kanban", [], kanban_issues, days=30)
    craft = res["dimension_scores"]["ticket_craft"]
    assert craft >= 25, f"Expected high craft score for #NoEstimates, got {craft}"
    assert res["metrics"]["estimation_model"] == "Throughput (#NoEstimates)"
    print("PASS: test_kanban_no_estimates_exemption")


def test_native_jira_flagged_blocker():
    """Verify Jira native flagged (Impediment) is captured as chronic blocker."""
    sys.path.insert(0, str(SCRIPTS_DIR))
    from squad_health_radar import analyze_squad

    blocked_issues = [
        {
            "key": "BLK-1",
            "fields": {
                "summary": "Payment webhook schema negotiation with vendor",
                "issuetype": {"name": "Story", "subtask": False},
                "status": {"name": "In Progress", "statusCategory": {"key": "indeterminate"}},
                "created": "2026-11-15T08:00:00.000Z",
                "updated": "2026-11-20T10:00:00.000Z",
                # Real Jira Cloud Flagged field is customfield_10021!
                "customfield_10021": [{"value": "Impediment"}],
                "description": "Waiting on external vendor specs.",
            },
        },
    ]

    res = analyze_squad("BLK", "Scrum", [], blocked_issues, days=30)
    m = res["metrics"]
    assert m["chronic_blockers_count"] == 1, f"Expected 1 chronic blocker, got {m['chronic_blockers_count']}"
    assert "Impediment" in m["chronic_blockers_samples"][0]["reason"]
    print("PASS: test_native_jira_flagged_blocker")


if __name__ == "__main__":
    test_squad_health_radar_json()
    test_squad_health_radar_table()
    test_audit_coaching_report_clean()
    test_audit_coaching_report_catches_blame()
    test_multilingual_and_custom_workflows()
    test_task_only_failure_demand_denominator()
    test_kanban_no_estimates_exemption()
def test_adf_checklist_acceptance_criteria():
    """Verify ADF rich interactive taskList/taskItem is recognized as Acceptance Criteria."""
    sys.path.insert(0, str(SCRIPTS_DIR))
    from squad_health_radar import analyze_squad

    adf_issue = [
        {
            "key": "ADF-1",
            "fields": {
                "summary": "Implement OAuth2 PKCE flow for mobile client",
                "issuetype": {"name": "Story", "subtask": False},
                "status": {"name": "Done", "statusCategory": {"key": "done"}},
                "created": "2026-11-01T08:00:00.000Z",
                "resolutiondate": "2026-11-04T17:00:00.000Z",
                "customfield_10016": 5,
                "description": {
                    "type": "doc",
                    "version": 1,
                    "content": [
                        {
                            "type": "paragraph",
                            "content": [{"type": "text", "text": "Secure mobile authorization with PKCE challenge."}],
                        },
                        {
                            "type": "taskList",
                            "attrs": {"localId": "tl-1"},
                            "content": [
                                {
                                    "type": "taskItem",
                                    "attrs": {"localId": "ti-1", "state": "DONE"},
                                    "content": [{"type": "text", "text": "Reject authorization code without code_verifier"}],
                                }
                            ],
                        },
                    ],
                },
            },
        }
    ]

    res = analyze_squad("ADF", "Scrum", [], adf_issue, days=30)
    m = res["metrics"]
    assert m["acceptance_criteria_pct"] == 100.0, f"Expected 100% AC from ADF taskList, got {m['acceptance_criteria_pct']}"
    print("PASS: test_adf_checklist_acceptance_criteria")


def test_cancelled_and_duplicate_resolutions_excluded():
    """Verify cancelled / won't do / duplicate tickets are excluded from delivery throughput."""
    sys.path.insert(0, str(SCRIPTS_DIR))
    from squad_health_radar import analyze_squad

    mixed_resolution_issues = [
        {
            "key": "REL-1",
            "fields": {
                "summary": "Completed search filter optimization",
                "issuetype": {"name": "Story", "subtask": False},
                "status": {"name": "Done", "statusCategory": {"key": "done"}},
                "resolution": {"name": "Done"},
                "created": "2026-11-01T08:00:00.000Z",
                "resolutiondate": "2026-11-04T17:00:00.000Z",
                "customfield_10016": 3,
            },
        },
        {
            "key": "REL-2",
            "fields": {
                "summary": "Obsolete export format request",
                "issuetype": {"name": "Story", "subtask": False},
                "status": {"name": "Done", "statusCategory": {"key": "done"}},
                "resolution": {"name": "Won't Do"},
                "created": "2026-05-01T08:00:00.000Z",
                "resolutiondate": "2026-11-05T17:00:00.000Z",
                "customfield_10016": 5,
            },
        },
        {
            "key": "REL-3",
            "fields": {
                "summary": "Duplicate auth token bug",
                "issuetype": {"name": "Bug", "subtask": False},
                "status": {"name": "Closed", "statusCategory": {"key": "done"}},
                "resolution": {"name": "Duplicate"},
                "created": "2026-10-01T08:00:00.000Z",
                "resolutiondate": "2026-11-06T17:00:00.000Z",
            },
        },
    ]

    res = analyze_squad("REL", "Kanban", [], mixed_resolution_issues, days=30)
    m = res["metrics"]
    assert m["done_in_window"] == 1, f"Expected 1 delivered item, got {m['done_in_window']}"
    assert m["cancelled_in_window"] == 2, f"Expected 2 cancelled items, got {m['cancelled_in_window']}"
    # REL-2 took 180 days from created to resolved, but must NOT skew cycle time
    assert m["median_cycle_days"] == 3, f"Expected cycle time = 3d, got {m['median_cycle_days']}"
    print("PASS: test_cancelled_and_duplicate_resolutions_excluded")


def test_missing_resolutiondate_on_done_status():
    """Verify issues marked Done without resolutiondate screen still capture completion date."""
    sys.path.insert(0, str(SCRIPTS_DIR))
    from squad_health_radar import analyze_squad

    missing_resdate_issues = [
        {
            "key": "MISS-1",
            "fields": {
                "summary": "Dark mode theme toggle",
                "issuetype": {"name": "Story", "subtask": False},
                "status": {"name": "Done", "statusCategory": {"key": "done"}},
                "resolutiondate": None,
                "updated": "2026-11-20T14:00:00.000Z",
                "created": "2026-11-15T10:00:00.000Z",
                "customfield_10016": 2,
            },
        },
    ]

    res = analyze_squad("MISS", "Scrum", [], missing_resdate_issues, days=30)
    m = res["metrics"]
    assert m["done_in_window"] == 1, f"Expected 1 done item despite null resolutiondate, got {m['done_in_window']}"
    print("PASS: test_missing_resolutiondate_on_done_status")


def test_stale_is_blocked_by_link_ignored_when_blocker_closed():
    """Verify issues linked to RESOLVED blockers are NOT falsely marked as blocked."""
    sys.path.insert(0, str(SCRIPTS_DIR))
    from squad_health_radar import analyze_squad

    stale_link_issues = [
        {
            "key": "LINK-1",
            "fields": {
                "summary": "Core gateway migration",
                "issuetype": {"name": "Story", "subtask": False},
                "status": {"name": "In Progress", "statusCategory": {"key": "indeterminate"}},
                "created": "2026-11-15T08:00:00.000Z",
                "updated": "2026-11-16T10:00:00.000Z",
                "issuelinks": [
                    {
                        "type": {"inward": "is blocked by", "outward": "blocks"},
                        "inwardIssue": {
                            "key": "INFRA-99",
                            "fields": {
                                "status": {"name": "Done", "statusCategory": {"key": "done"}},
                                "resolution": {"name": "Done"},
                            },
                        },
                    }
                ],
                "description": "Dependencies resolved.",
            },
        },
    ]

    res = analyze_squad("LINK", "Kanban", [], stale_link_issues, days=30)
    m = res["metrics"]
    assert m["chronic_blockers_count"] == 0, f"Expected 0 blockers because INFRA-99 is Done, got {m['chronic_blockers_count']}"
    print("PASS: test_stale_is_blocked_by_link_ignored_when_blocker_closed")


def test_workflow_kickback_and_direct_to_done():
    """Verify changelog handling for kickbacks to backlog and direct To-Do -> Done items."""
    sys.path.insert(0, str(SCRIPTS_DIR))
    from squad_health_radar import analyze_squad

    workflow_issues = [
        # Kickback issue: created in Jan, moved to In Progress in Feb, kicked back to Backlog, pulled in Nov and finished in 3 days
        {
            "key": "KICK-1",
            "fields": {
                "summary": "Complex billing engine revamp",
                "issuetype": {"name": "Story", "subtask": False},
                "status": {"name": "Done", "statusCategory": {"key": "done"}},
                "created": "2026-01-10T10:00:00.000Z",
                "resolutiondate": "2026-11-15T10:00:00.000Z",
                "customfield_10016": 5,
            },
            "changelog": {
                "histories": [
                    {
                        "created": "2026-02-01T09:00:00.000Z",
                        "items": [{"field": "status", "fromString": "To Do", "toString": "In Progress"}],
                    },
                    {
                        "created": "2026-02-05T09:00:00.000Z",
                        "items": [{"field": "status", "fromString": "In Progress", "toString": "To Do"}],
                    },
                    {
                        "created": "2026-11-12T09:00:00.000Z",
                        "items": [{"field": "status", "fromString": "To Do", "toString": "In Progress"}],
                    },
                    {
                        "created": "2026-11-15T10:00:00.000Z",
                        "items": [{"field": "status", "fromString": "In Progress", "toString": "Done"}],
                    },
                ]
            },
        },
        # Direct to Done issue: went straight from To Do to Done with 0 in-progress time
        {
            "key": "DIR-1",
            "fields": {
                "summary": "Fix typo in legal disclaimer",
                "issuetype": {"name": "Task", "subtask": False},
                "status": {"name": "Done", "statusCategory": {"key": "done"}},
                "created": "2026-11-10T10:00:00.000Z",
                "resolutiondate": "2026-11-10T11:00:00.000Z",
            },
            "changelog": {
                "histories": [
                    {
                        "created": "2026-11-10T11:00:00.000Z",
                        "items": [{"field": "status", "fromString": "To Do", "toString": "Done"}],
                    }
                ]
            },
        },
    ]

    res = analyze_squad("WF", "Kanban", [], workflow_issues, days=30)
    m = res["metrics"]
    assert m["direct_to_done_count"] == 1
    assert m["done_in_window"] == 2
    # KICK-1 active cycle time is 7 days (4d in Feb + 3d in Nov; 270d in Backlog excluded)
    # DIR-1 cycle time is 0 days (direct to done)
    # Median of [0, 7] is 3.5 days!
    assert m["p50_cycle_days"] == 3.5, f"Expected median cycle time = 3.5d (median of 0d and 7d), got {m['p50_cycle_days']}"
    print("PASS: test_workflow_kickback_and_direct_to_done")


def test_pure_percentile_aging_wip_no_dead_zones():
    """Verify aging WIP uses pure P85/P95 percentiles without hardcoded day contradictions."""
    sys.path.insert(0, str(SCRIPTS_DIR))
    from squad_health_radar import analyze_squad

    # Squad with fast throughput (P50 = 2d, P85 = 4d, P95 = 5d)
    completed_fast = [
        {
            "key": f"FAST-{i}",
            "fields": {
                "summary": f"Fast task {i}",
                "issuetype": {"name": "Story", "subtask": False},
                "status": {"name": "Done", "statusCategory": {"key": "done"}},
                "created": f"2026-11-{10+i:02d}T08:00:00.000Z",
                "resolutiondate": f"2026-11-{12+i:02d}T17:00:00.000Z",
                "customfield_10016": 2,
            },
        }
        for i in range(6)
    ]
    # An active ticket that is 5 days old (> P85 which is 4d) must be detected as aging WIP, even though 5d <= 7d!
    active_item = {
        "key": "FAST-WIP",
        "fields": {
            "summary": "Stuck in code review",
            "issuetype": {"name": "Story", "subtask": False},
            "status": {"name": "In Progress", "statusCategory": {"key": "indeterminate"}},
            "created": "2026-11-28T08:00:00.000Z",
            "updated": "2026-11-28T08:00:00.000Z",
            "customfield_10016": 2,
        },
    }

    res = analyze_squad("FAST", "Kanban", [], completed_fast + [active_item], days=30)
    m = res["metrics"]
    assert m["has_sufficient_history"] is True
    assert m["p85_cycle_days"] <= 4.0
    assert m["aging_wip_count"] == 1, f"Expected 5-day item to breach P85 (4d), got {m['aging_wip_count']}"
    print("PASS: test_pure_percentile_aging_wip_no_dead_zones")


if __name__ == "__main__":
    test_squad_health_radar_json()
    test_squad_health_radar_table()
    test_audit_coaching_report_clean()
    test_audit_coaching_report_catches_blame()
    test_multilingual_and_custom_workflows()
    test_task_only_failure_demand_denominator()
    test_kanban_no_estimates_exemption()
    test_native_jira_flagged_blocker()
    test_adf_checklist_acceptance_criteria()
    test_cancelled_and_duplicate_resolutions_excluded()
    test_missing_resolutiondate_on_done_status()
    test_stale_is_blocked_by_link_ignored_when_blocker_closed()
    test_workflow_kickback_and_direct_to_done()
    test_pure_percentile_aging_wip_no_dead_zones()
    print("ALL TESTS PASSED SUCCESSFULLY!")
