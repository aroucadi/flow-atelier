#!/usr/bin/env python3
"""
squad_health_radar.py — Multi-Squad Jira Flow & Engineering Delivery Diagnostics Engine.

Zero-dependency Python 3 standard library tool for the `flow-radar` skill.
Supports three input modes:
  1. Live Read-Only Jira Cloud API (--projects BOP,HDG,SO40):
     Queries Jira REST API v3 and Jira Agile API v1.0 using env vars
     JIRA_EMAIL, JIRA_API_TOKEN, and optional JIRA_BASE_URL.
  2. Offline / Teamwork Graph JSON Snapshot (--input snapshot.json):
     Analyzes pre-exported or Teamwork Graph JSON without network access.
  3. Automatic Context Discovery:
     If neither --projects nor --input is supplied, checks .agents/squad-portfolio.md
     for configured project keys.

Computes 100-Point Squad Health Score across 4 core flow dimensions:
  - Cadence & Sprint Hygiene (25 pts): Scrum vs Kanban, overdue sprints, sprint goals
  - Flow & Aging WIP (25 pts): P50/P85/P95 cycle & lead time, pure percentile aging WIP, active blockers
  - Issue-Type Mix (20 pts): Configurable Failure Demand % (Defects / Total standard delivery), orphan rate
  - Backlog & Ticket Craft (30 pts): Description quality, Acceptance Criteria, Estimation (with #NoEstimates exemption), stale backlog

Exit Codes:
  0 — Clean diagnostic run (all squads >= min-score)
  1 — Completed cleanly, but one or more squads scored below --min-score (at-risk)
  2 — Missing credentials, network/HTTP error, or invalid CLI arguments
"""

from __future__ import annotations

import argparse
import base64
import datetime
import json
import os
import re
import statistics
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

DEFAULT_JIRA_BASE_URL = os.environ.get("JIRA_BASE_URL", "").strip()

# Multilingual Acceptance Criteria detection (English, French, German, Spanish, ADF checklists)
ACCEPTANCE_RE = re.compile(
    r"\b(crit[eè]res?\s+d['’]acceptation|acceptance\s+criteria|[eé]tant\s+donn[eé]|"
    r"given\s+.+when|quand\s+.+alors|r[eé]sultat\s+attendu|cas\s+de\s+test|"
    r"criterios\s+de\s+aceptaci[oó]n|akzeptanzkriterien|\bAC\s*:|\bDoD\s*:)\b",
    re.IGNORECASE,
)

# Blocker and impediment status vocabulary
BLOCKED_STATUS_RE = re.compile(
    r"\b(blocked|bloqu[eé]|impediment|en\s+attente|on\s+hold|bloqueado|blockiert|waiting|stuck)\b",
    re.IGNORECASE,
)

# Excluded resolutions representing abandoned / cancelled work rather than delivered customer value
DEFAULT_EXCLUDED_RESOLUTIONS: Set[str] = {
    "won't do", "won't fix", "wontfix", "wont do", "duplicate",
    "cancelled", "canceled", "rejected", "cannot reproduce",
    "declined", "abandoned", "invalid", "incomplete",
    "hors périmètre", "annulé", "rejeté", "doublon", "ne sera pas fait"
}

# Configurable issue type classification table per project
DEFAULT_ISSUE_TYPE_CONFIG: Dict[str, List[str]] = {
    "defects": [
        "bug", "defect", "anomalie", "incident", "production bug",
        "bogue", "faute", "hotfix", "correction", "problem"
    ],
    "standard": [
        "story", "task", "user story", "récit", "feature", "spike",
        "enabler", "techdebt", "improvement", "évol", "evolution", "tâche"
    ],
    "epics": [
        "epic", "initiative", "thème", "theme", "capability", "feature group"
    ],
    "subtasks": [
        "sub-task", "subtask", "sous-tâche", "sous tâche", "subtarea", "unteraufgabe"
    ],
}

# Candidate custom fields for Flagged (auto-discovered dynamically via /rest/api/3/field)
FLAGGED_FIELD_CANDIDATES = [
    "customfield_10021",  # standard Jira Cloud Flagged
    "customfield_10000",
    "customfield_10019",
    "customfield_10025",
]

# Candidate custom fields for Sprint (auto-discovered dynamically via /rest/api/3/field)
SPRINT_FIELD_CANDIDATES = [
    "customfield_10020",  # Jira Cloud standard Sprint
    "customfield_10007",  # Jira Data Center / Server Sprint
    "customfield_10010",
    "customfield_10008",
    "sprint",
]

# Candidate custom fields for Story Points (auto-discovered dynamically via /rest/api/3/field)
ESTIMATION_FIELD_CANDIDATES = [
    "customfield_10016",  # Jira Cloud standard Story Points
    "customfield_10026",  # Jira Cloud alternative Story Points
    "customfield_10028",  # Jira Data Center Story Points
    "customfield_10034",
    "customfield_10004",
    "customfield_10002",
    "customfield_10106",
    "story_points",
    "storyPoints",
]

REQUEST_FIELDS = [
    "summary",
    "status",
    "issuetype",
    "priority",
    "project",
    "created",
    "updated",
    "resolutiondate",
    "resolution",
    "duedate",
    "description",
    "parent",
    "issuelinks",
    "flagged",
    "customfield_10016",
    "customfield_10020",
    "customfield_10021",
    "customfield_10026",
    "customfield_10028",
]


class IssueHierarchyTier:
    """Universal structural classification for Jira issue types."""
    EPIC = "epic"          # Level 1+: Epics, Features, Initiatives, Capabilities
    STANDARD = "standard"  # Level 0: Stories, Tasks, Features, Enablers, Spikes, TechDebts
    SUBTASK = "subtask"    # Level -1: Sub-tasks
    DEFECT = "defect"      # Level 0 Defect: Bugs, Anomalies, Incidents, Defects


def utc_today() -> datetime.date:
    return datetime.datetime.now(datetime.timezone.utc).date()


def parse_iso_date(val: Any) -> Optional[datetime.date]:
    if not val or not isinstance(val, str):
        return None
    try:
        return datetime.datetime.strptime(val[:10], "%Y-%m-%d").date()
    except ValueError:
        return None


def extract_adf_text(node: Any) -> str:
    """Flatten Atlassian Document Format (ADF) JSON or plain text safely."""
    if node is None:
        return ""
    if isinstance(node, str):
        return node
    if isinstance(node, list):
        return " ".join(extract_adf_text(i) for i in node if i is not None)
    if isinstance(node, dict):
        parts: List[str] = []
        if isinstance(node.get("text"), str):
            parts.append(node["text"])
        if "content" in node:
            parts.append(extract_adf_text(node["content"]))
        return " ".join(p for p in parts if p)
    return ""


def has_adf_task_list(node: Any) -> bool:
    """Detect native Atlassian Document Format (ADF) interactive checklist items."""
    if isinstance(node, dict):
        if node.get("type") in {"taskList", "taskItem"}:
            return True
        for val in node.values():
            if has_adf_task_list(val):
                return True
    elif isinstance(node, list):
        for item in node:
            if has_adf_task_list(item):
                return True
    return False


def classify_status_category(status_obj: Any) -> str:
    """
    Universally classify Jira status into 'new', 'indeterminate', 'done', or 'unknown'.
    Prioritizes Jira canonical statusCategory.key ('new', 'indeterminate', 'done') and id (2, 4, 3),
    while supporting statusCategory.name and multilingual status names.
    """
    if not isinstance(status_obj, dict):
        return "unknown"
    cat_obj = status_obj.get("statusCategory") or {}
    key = str(cat_obj.get("key", "")).strip().lower()
    if key in {"new", "indeterminate", "done"}:
        return key

    cat_id = cat_obj.get("id")
    if cat_id == 2:
        return "new"
    elif cat_id == 4:
        return "indeterminate"
    elif cat_id == 3:
        return "done"

    cat_name = str(cat_obj.get("name", "")).strip().lower()
    if cat_name in {"done", "terminé", "termine", "complete", "completed", "closed"}:
        return "done"
    if cat_name in {"in progress", "en cours", "indeterminate", "in development", "active"}:
        return "indeterminate"
    if cat_name in {"to do", "à faire", "a faire", "new", "backlog", "open", "ouvert"}:
        return "new"

    status_name = str(status_obj.get("name", "")).strip().lower()
    if any(w in status_name for w in ["done", "terminé", "termine", "closed", "fermé", "resolved", "résolu", "livré", "deployed", "released"]):
        return "done"
    if any(w in status_name for w in ["in progress", "en cours", "dev", "review", "test", "qa", "uat", "wip", "actif", "working"]):
        return "indeterminate"
    if any(w in status_name for w in ["to do", "à faire", "a faire", "backlog", "open", "ouvert", "new", "nouveau", "selected"]):
        return "new"

    return "indeterminate"


def classify_issuetype(
    issuetype_obj: Any,
    custom_mappings: Optional[Dict[str, List[str]]] = None
) -> str:
    """
    Categorizes Jira issue type using native subtask flag, hierarchy level, and configurable taxonomy.
    Returns one of IssueHierarchyTier constants: 'epic', 'standard', 'subtask', 'defect'.
    """
    if not isinstance(issuetype_obj, dict):
        return IssueHierarchyTier.STANDARD

    # 1. Native Jira subtask flag
    if issuetype_obj.get("subtask") is True:
        return IssueHierarchyTier.SUBTASK

    # 2. Native Jira hierarchyLevel (0 = Standard, >0 = Epic/Initiative, <0 = Subtask)
    h_level = issuetype_obj.get("hierarchyLevel")
    if isinstance(h_level, int):
        if h_level > 0:
            return IssueHierarchyTier.EPIC
        elif h_level < 0:
            return IssueHierarchyTier.SUBTASK

    name = str(issuetype_obj.get("name", "")).strip().lower()
    mappings = custom_mappings if custom_mappings else DEFAULT_ISSUE_TYPE_CONFIG

    # 3. Check configurable defect mappings
    for term in mappings.get("defects", []):
        if term.lower() in name:
            return IssueHierarchyTier.DEFECT

    # 4. Check configurable subtask mappings
    for term in mappings.get("subtasks", []):
        if term.lower() in name:
            return IssueHierarchyTier.SUBTASK

    # 5. Check configurable epic mappings
    for term in mappings.get("epics", []):
        if term.lower() in name:
            return IssueHierarchyTier.EPIC

    # 6. Check configurable standard mappings
    for term in mappings.get("standard", []):
        if term.lower() in name:
            return IssueHierarchyTier.STANDARD

    return IssueHierarchyTier.STANDARD


def is_valid_delivery_resolution(fields: Dict[str, Any], excluded_resolutions: Optional[Set[str]] = None) -> bool:
    """
    Verify whether an issue's resolution represents delivered value or abandoned work.
    Returns False for Cancelled, Won't Fix, Duplicate, Rejected, etc.
    """
    res_obj = fields.get("resolution")
    if not res_obj:
        # Many enterprise workflows don't set a resolution screen on Done; treat as valid Done
        return True

    res_name = str(res_obj.get("name", "")).strip().lower()
    excluded = excluded_resolutions if excluded_resolutions is not None else DEFAULT_EXCLUDED_RESOLUTIONS
    return res_name not in excluded


def extract_completion_date(
    fields: Dict[str, Any],
    changelog: Optional[Dict[str, Any]] = None
) -> Optional[datetime.date]:
    """
    Safely extract completion date handling missing resolutiondate on Done issues.
    1. Primary: fields.resolutiondate
    2. Fallback: Transition timestamp into statusCategory 'done' from changelog
    3. Final fallback: fields.updated (if statusCategory is 'done')
    """
    res_dt = parse_iso_date(fields.get("resolutiondate"))
    if res_dt:
        return res_dt

    status_obj = fields.get("status") or {}
    if classify_status_category(status_obj) == "done":
        if changelog:
            for h in reversed(changelog.get("histories", [])):
                for item in h.get("items", []):
                    if item.get("field") == "status":
                        to_cat = classify_status_category({"name": item.get("toString", "")})
                        if to_cat == "done":
                            dt = parse_iso_date(h.get("created"))
                            if dt:
                                return dt
        return parse_iso_date(fields.get("updated"))
    return None


def is_issue_blocked(
    fields: Dict[str, Any],
    status_name: str,
    custom_flagged_field: Optional[str] = None,
) -> Tuple[bool, str]:
    """
    Detect whether an issue is ACTUALLY blocked.
      1. Jira Flagged custom field (auto-discovered customfield_XXXXX or candidate lookup for Impediment flag).
      2. Explicit status name matching blocker vocabulary.
      3. Inward issue link of type 'is blocked by' linked to an UNRESOLVED ticket.
         (Note: Only checks inward links. Relies strictly on statusCategory != 'done'
          because minified inwardIssue.fields does not return resolution).
    """
    # 1. Jira Flagged custom field (Impediment)
    flag_keys = [custom_flagged_field] if custom_flagged_field else []
    flag_keys.extend(FLAGGED_FIELD_CANDIDATES)
    flag_keys.append("flagged")  # backward compatibility for fixtures

    for k in flag_keys:
        if not k:
            continue
        val = fields.get(k)
        if isinstance(val, list) and any("impediment" in str(x).lower() or "flag" in str(x).lower() for x in val):
            return True, "Jira Flag (Impediment)"
        if isinstance(val, dict) and "impediment" in str(val).lower():
            return True, "Jira Flag (Impediment)"

    # 2. Status name vocabulary check
    if BLOCKED_STATUS_RE.search(status_name):
        return True, f"Status: {status_name}"

    # 3. Inward Issue Links ('is blocked by' an open, unresolved issue)
    links = fields.get("issuelinks") or []
    for link in links:
        link_type = link.get("type") or {}
        inward_desc = str(link_type.get("inward", "")).lower()
        if any(term in inward_desc for term in ["blocked by", "bloqué par", "depends on", "dépend de"]):
            inward = link.get("inwardIssue") or {}
            if inward:
                in_fields = inward.get("fields") or {}
                in_status_cat = classify_status_category(in_fields.get("status"))
                if in_status_cat != "done":
                    return True, f"Blocked by open issue {inward.get('key', 'linked issue')}"

    return False, ""


def extract_flow_intervals(
    changelog: Optional[Dict[str, Any]],
    created_dt: Optional[datetime.date],
    resolved_dt: Optional[datetime.date],
) -> Dict[str, Any]:
    """
    Inspects status transitions from changelog to resolve:
      - Kickbacks: Sums cumulative active intervals spent in 'indeterminate' status across all spells.
      - Direct to Done: Dragged straight To Do -> Done without In Progress (cycle time = 0d).
      - Reopens: Moved from Done back to In Progress / To Do.
    """
    if not changelog or not changelog.get("histories"):
        return {
            "work_started_dt": None,
            "cumulative_active_days": None,
            "is_direct_to_done": False,
            "was_kicked_back": False,
            "was_reopened": False,
        }

    transitions: List[Tuple[datetime.date, str, str]] = []
    for h in changelog.get("histories", []):
        dt = parse_iso_date(h.get("created"))
        if not dt:
            continue
        for item in h.get("items", []):
            if item.get("field") == "status":
                from_cat = classify_status_category({"name": item.get("fromString", "")})
                to_cat = classify_status_category({"name": item.get("toString", "")})
                transitions.append((dt, from_cat, to_cat))

    transitions.sort(key=lambda x: x[0])

    was_kicked_back = False
    was_reopened = False
    first_active_dt = None
    last_active_dt = None
    active_entry_dt = None
    cumulative_active_days = 0

    for dt, from_cat, to_cat in transitions:
        # Reopen: from done back to new or indeterminate
        if from_cat == "done" and to_cat in {"new", "indeterminate"}:
            was_reopened = True

        # Kickback: from indeterminate back to new (backlog)
        if from_cat == "indeterminate" and to_cat == "new":
            was_kicked_back = True
            if active_entry_dt:
                cumulative_active_days += max(0, (dt - active_entry_dt).days)
                active_entry_dt = None

        # Entering active work
        if to_cat == "indeterminate":
            if not first_active_dt:
                first_active_dt = dt
            last_active_dt = dt
            active_entry_dt = dt

        # Completing work
        if to_cat == "done":
            if active_entry_dt:
                cumulative_active_days += max(0, (dt - active_entry_dt).days)
                active_entry_dt = None

    has_indeterminate = any(to_cat == "indeterminate" for _, _, to_cat in transitions)
    has_done = any(to_cat == "done" for _, _, to_cat in transitions)
    is_direct_to_done = (not has_indeterminate and has_done)

    return {
        "work_started_dt": last_active_dt if was_kicked_back else (first_active_dt or last_active_dt),
        "cumulative_active_days": cumulative_active_days if (cumulative_active_days > 0 or has_indeterminate) else None,
        "is_direct_to_done": is_direct_to_done,
        "was_kicked_back": was_kicked_back,
        "was_reopened": was_reopened,
    }


def extract_story_points(fields: Dict[str, Any], custom_field_hint: Optional[str] = None) -> Optional[float]:
    """Dynamically discover and extract story point or estimation value from issue fields."""
    if custom_field_hint and custom_field_hint in fields:
        val = fields[custom_field_hint]
        if isinstance(val, (int, float)) and val >= 0:
            return float(val)

    for c in ESTIMATION_FIELD_CANDIDATES:
        if c in fields:
            val = fields[c]
            if isinstance(val, (int, float)) and val >= 0:
                return float(val)
            if isinstance(val, str) and val.replace(".", "", 1).isdigit():
                return float(val)

    return None


def extract_sprint_start_date(
    fields: Dict[str, Any],
    custom_sprint_field: Optional[str] = None
) -> Optional[datetime.date]:
    """Extract start date of the active sprint using dynamic sprint field or candidate lookup."""
    candidate_keys = [custom_sprint_field] if custom_sprint_field else []
    candidate_keys.extend(SPRINT_FIELD_CANDIDATES)

    for key in candidate_keys:
        if not key:
            continue
        sprints = fields.get(key)
        if isinstance(sprints, list) and sprints:
            for sp in sprints:
                if isinstance(sp, dict) and str(sp.get("state", "")).lower() == "active":
                    return parse_iso_date(sp.get("startDate"))
            latest = sprints[-1]
            if isinstance(latest, dict):
                return parse_iso_date(latest.get("startDate"))
    return None


def discover_projects_from_portfolio(base_dir: Path) -> List[str]:
    """Inspect .agents/squad-portfolio.md to discover project keys automatically."""
    candidates = [
        base_dir / ".agents" / "squad-portfolio.md",
        base_dir / "squad-portfolio.md",
        Path.cwd() / ".agents" / "squad-portfolio.md",
    ]
    for c in candidates:
        if c.is_file():
            try:
                content = c.read_text(encoding="utf-8", errors="replace")
                keys: List[str] = []
                for match in re.finditer(r"\|\s*`?[A-Za-z0-9 _-]+`?\s*\|\s*`?([A-Z][A-Z0-9]{1,9})`?\s*\|", content):
                    key = match.group(1).strip()
                    if key not in {"KEY", "PROJECT"} and key not in keys:
                        keys.append(key)
                if keys:
                    return keys
            except OSError:
                pass
    return []


class JiraAgileClient:
    """Read-only Jira Cloud v3 + Agile v1.0 client with lean field requests and rate-limit guardrails."""

    def __init__(self, base_url: str, email: str, token: str, timeout: int = 25) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        raw = f"{email}:{token}".encode("utf-8")
        self._auth = "Basic " + base64.b64encode(raw).decode("ascii")
        self.discovered_estimation_field: Optional[str] = None
        self.discovered_sprint_field: Optional[str] = None
        self.discovered_flagged_field: Optional[str] = None

    def request_json(self, method: str, path: str, payload: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        url = f"{self.base_url}{path}"
        headers = {
            "Authorization": self._auth,
            "Accept": "application/json",
            "Content-Type": "application/json",
            "User-Agent": "flow-radar/1.0",
        }
        data = json.dumps(payload).encode("utf-8") if payload is not None else None
        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                body = resp.read().decode("utf-8", errors="replace")
                return json.loads(body) if body else {}
        except urllib.error.HTTPError as exc:
            err = exc.read().decode("utf-8", errors="replace")[:260]
            raise RuntimeError(f"Jira HTTP {exc.code} on {path}: {err}") from exc
        except urllib.error.URLError as exc:
            raise RuntimeError(f"Network error contacting Jira ({self.base_url}): {exc.reason}") from exc

    def discover_fields(self) -> None:
        """Query Jira /rest/api/3/field to locate Story Points, Sprint, and Flagged field IDs dynamically."""
        try:
            fields = self.request_json("GET", "/rest/api/3/field")
            if isinstance(fields, list):
                for f in fields:
                    fid = str(f.get("id", ""))
                    name = str(f.get("name", "")).lower()
                    schema = f.get("schema") or {}
                    custom_type = str(schema.get("custom", "")).lower()

                    # 1. Sprint field: com.pyxis.greenhopper.jira:gh-sprint
                    if "gh-sprint" in custom_type or name == "sprint":
                        if not self.discovered_sprint_field:
                            self.discovered_sprint_field = fid

                    # 2. Story Points field: float / storypoint
                    if "story point" in name or name == "estimation" or "storypoint" in custom_type:
                        if not self.discovered_estimation_field:
                            self.discovered_estimation_field = fid

                    # 3. Flagged custom field (native Jira impediment flag)
                    if name == "flagged" or ("flag" in name and ("multicheckbox" in custom_type or "flag" in custom_type)):
                        if not self.discovered_flagged_field:
                            self.discovered_flagged_field = fid
        except Exception:
            pass

    def fetch_project_issues(self, project_key: str, days: int, max_results: int = 100) -> List[Dict[str, Any]]:
        """
        Fetch project issues with lean field projection and changelog expansion only on recent/active items.
        Strictly scopes JQL to 'In Progress' and recent 'Done' to avoid pulling untouched backlogs.
        """
        jql = (
            f'project = "{project_key}" AND '
            f'(statusCategory = "In Progress" OR (statusCategory = Done AND statusCategoryChangedDate >= -{days}d)) '
            f'ORDER BY updated DESC'
        )
        fields_to_request = list(REQUEST_FIELDS)
        if self.discovered_estimation_field and self.discovered_estimation_field not in fields_to_request:
            fields_to_request.append(self.discovered_estimation_field)
        if self.discovered_sprint_field and self.discovered_sprint_field not in fields_to_request:
            fields_to_request.append(self.discovered_sprint_field)
        if self.discovered_flagged_field and self.discovered_flagged_field not in fields_to_request:
            fields_to_request.append(self.discovered_flagged_field)

        payload = {
            "jql": jql,
            "maxResults": max_results,
            "fields": fields_to_request,
            "expand": ["changelog"],
        }
        try:
            data = self.request_json("POST", "/rest/api/3/search/jql", payload)
            issues = data.get("issues", [])
        except RuntimeError as exc:
            # Fallback for Jira versions where statusCategoryChangedDate or /search/jql is unsupported
            jql_fallback = (
                f'project = "{project_key}" AND '
                f'(statusCategory = "In Progress" OR (statusCategory = Done AND updated >= -{days}d)) '
                f'ORDER BY updated DESC'
            )
            payload_fallback = {"jql": jql_fallback, "maxResults": max_results, "fields": fields_to_request}
            try:
                data = self.request_json("POST", "/rest/api/3/search", payload_fallback)
                issues = data.get("issues", [])
            except RuntimeError:
                raise exc

        # Lean filter in memory: strip non-status changelogs immediately to reduce memory overhead
        for iss in issues:
            cl = iss.get("changelog")
            if cl and "histories" in cl:
                lean_histories = []
                for h in cl.get("histories", []):
                    status_items = [it for it in h.get("items", []) if it.get("field") == "status"]
                    if status_items:
                        lean_histories.append({
                            "created": h.get("created"),
                            "items": status_items,
                        })
                iss["changelog"] = {"histories": lean_histories}

        return issues

    def fetch_project_boards_and_sprints(self, project_key: str) -> Tuple[str, List[Dict[str, Any]]]:
        """Detect Scrum vs Kanban board and fetch active/recent sprints if Scrum."""
        try:
            b_data = self.request_json(
                "GET",
                f"/rest/agile/1.0/board?projectKeyOrId={urllib.parse.quote(project_key)}&maxResults=10",
            )
            boards = b_data.get("values") or []
            if not boards:
                return "Unknown", []
            scrum_boards = [b for b in boards if str(b.get("type", "")).lower() == "scrum"]
            primary = scrum_boards[0] if scrum_boards else boards[0]
            mode = "Scrum" if str(primary.get("type", "")).lower() == "scrum" else "Kanban"
            if mode != "Scrum":
                return mode, []

            bid = primary.get("id")
            s_data = self.request_json(
                "GET",
                f"/rest/agile/1.0/board/{bid}/sprint?state=active,closed&maxResults=10",
            )
            return mode, s_data.get("values") or []
        except RuntimeError:
            return "Unknown", []


def analyze_squad(
    project_key: str,
    mode: str,
    sprints: Sequence[Dict[str, Any]],
    issues: Sequence[Dict[str, Any]],
    days: int,
    estimation_field_hint: Optional[str] = None,
    sprint_field_hint: Optional[str] = None,
    flagged_field_hint: Optional[str] = None,
    issue_type_mappings: Optional[Dict[str, List[str]]] = None,
    excluded_resolutions: Optional[Set[str]] = None,
) -> Dict[str, Any]:
    """
    Compute macro/micro Engineering Flow metrics and 100-point Squad Health Score.
    Fully generic across all Jira workflow schemes, multilingual statuses, and issue hierarchies.
    """
    today = utc_today()

    # --- 1. Cadence & Sprint Hygiene (25 pts) ---
    cadence_score = 25
    overdue_sprints: List[Dict[str, Any]] = []
    missing_goal_sprints = 0
    active_sprints = [s for s in sprints if str(s.get("state", "")).lower() == "active"]
    recent_sprints = list(sprints)[-5:]

    if mode == "Scrum":
        for sp in active_sprints:
            end_dt = parse_iso_date(sp.get("endDate"))
            if end_dt and end_dt < today:
                overdue_days = (today - end_dt).days
                overdue_sprints.append({"name": sp.get("name", ""), "overdue_days": overdue_days})
        for sp in recent_sprints:
            if not str(sp.get("goal") or "").strip():
                missing_goal_sprints += 1

        if any(o["overdue_days"] > 2 for o in overdue_sprints):
            cadence_score -= 12
        elif overdue_sprints:
            cadence_score -= 5
        if recent_sprints and (missing_goal_sprints / len(recent_sprints)) > 0.5:
            cadence_score -= 6
        if not active_sprints and sprints:
            cadence_score -= 4
    elif mode == "Unknown":
        has_sprint_field = any(bool((i.get("fields") or {}).get("customfield_10020")) for i in issues)
        mode = "Scrum" if has_sprint_field else "Kanban"

    # --- 2. Generic Flow, Issue Mix & Ticket Craft ---
    type_counts: Dict[str, int] = {}
    type_categories: Dict[str, str] = {}
    cycle_days_list: List[int] = []
    lead_days_list: List[int] = []
    active_wip_items: List[Dict[str, Any]] = []
    chronic_blockers: List[Dict[str, Any]] = []
    breached_due: List[str] = []
    stale_backlog_count = 0
    open_todo_count = 0
    done_recent_count = 0
    cancelled_count = 0
    direct_to_done_count = 0
    reopened_count = 0

    total_non_sub = 0
    desc_ok = 0
    story_total = 0
    story_ac_ok = 0
    story_est_ok = 0
    non_sub_parent_ok = 0
    priority_ok = 0
    all_story_estimations: List[Optional[float]] = []

    for iss in issues:
        key = str(iss.get("key") or "")
        f = iss.get("fields") or {}
        cl = iss.get("changelog")
        itype_obj = f.get("issuetype") or {}
        itype_name = str(itype_obj.get("name") or "Standard")
        type_counts[itype_name] = type_counts.get(itype_name, 0) + 1

        tier = classify_issuetype(itype_obj, issue_type_mappings)
        type_categories[itype_name] = tier

        status_obj = f.get("status") or {}
        status_name = str(status_obj.get("name") or "")
        status_cat_key = classify_status_category(status_obj)

        created_dt = parse_iso_date(f.get("created"))
        updated_dt = parse_iso_date(f.get("updated"))
        resolved_dt = extract_completion_date(f, cl)
        due_dt = parse_iso_date(f.get("duedate"))
        sprint_start_dt = extract_sprint_start_date(f, sprint_field_hint)

        is_done = (status_cat_key == "done")
        is_in_prog = (status_cat_key == "indeterminate")
        is_todo = (status_cat_key == "new")
        is_subtask = (tier == IssueHierarchyTier.SUBTASK)

        # Inspect changelog for kickbacks, reopens, and direct-to-done
        flow_info = extract_flow_intervals(cl, created_dt, resolved_dt)
        if flow_info["was_reopened"]:
            reopened_count += 1
        if flow_info["is_direct_to_done"]:
            direct_to_done_count += 1

        # Check resolution validity: exclude cancelled / won't do / duplicate from delivery metrics
        is_valid_delivery = is_valid_delivery_resolution(f, excluded_resolutions)
        if is_done and not is_valid_delivery:
            cancelled_count += 1

        # Cycle Time vs Lead Time (Standard deliverables only, excluding subtasks and cancelled work)
        if is_done and resolved_dt and created_dt and not is_subtask and is_valid_delivery:
            if (today - resolved_dt).days <= days:
                done_recent_count += 1
                lead_days = max(0, (resolved_dt - created_dt).days)
                lead_days_list.append(lead_days)

                # Determine true cycle time:
                # 1. Direct to Done: 0 days
                # 2. Cumulative active intervals across all indeterminate spells (handles kickbacks)
                # 3. Work started timestamp
                # 4. Sprint start fallback
                # 5. Lead time fallback
                if flow_info["is_direct_to_done"]:
                    cycle_days = 0
                elif flow_info["cumulative_active_days"] is not None:
                    cycle_days = flow_info["cumulative_active_days"]
                elif flow_info["work_started_dt"]:
                    cycle_days = max(0, (resolved_dt - flow_info["work_started_dt"]).days)
                elif sprint_start_dt and sprint_start_dt <= resolved_dt:
                    cycle_days = max(0, (resolved_dt - sprint_start_dt).days)
                else:
                    cycle_days = lead_days

                cycle_days_list.append(cycle_days)

        # Active WIP tracking (only active in-progress deliverables)
        if is_in_prog and not is_subtask:
            if flow_info["work_started_dt"]:
                wip_age = max(0, (today - flow_info["work_started_dt"]).days)
            elif sprint_start_dt:
                wip_age = max(0, (today - sprint_start_dt).days)
            else:
                wip_age = (today - updated_dt).days if updated_dt else 0

            stale_d = (today - updated_dt).days if updated_dt else 0
            blocked, blocker_reason = is_issue_blocked(f, status_name, flagged_field_hint)

            wip_item = {
                "key": key,
                "status": status_name,
                "age_days": wip_age,
                "days_untouched": stale_d,
                "is_blocked": blocked,
                "blocker_reason": blocker_reason,
            }
            active_wip_items.append(wip_item)

            if blocked and stale_d >= 3:
                chronic_blockers.append({
                    "key": key,
                    "status": status_name,
                    "days_untouched": stale_d,
                    "reason": blocker_reason,
                })

        # Backlog Hygiene
        if is_todo:
            open_todo_count += 1
            if updated_dt and (today - updated_dt).days > 90:
                stale_backlog_count += 1

        # Due Date breach
        if not is_done and due_dt and due_dt < today:
            breached_due.append(key)

        # Ticket Craft & Specification Quality
        if not is_subtask:
            total_non_sub += 1
            desc_node = f.get("description")
            desc_text = extract_adf_text(desc_node)
            if len(desc_text.strip()) >= 80:
                desc_ok += 1
            if f.get("parent"):
                non_sub_parent_ok += 1
            prio = str(((f.get("priority") or {}).get("name")) or "").strip()
            if prio:
                priority_ok += 1

            has_ac = bool(ACCEPTANCE_RE.search(desc_text) or has_adf_task_list(desc_node))
            pts = extract_story_points(f, estimation_field_hint)
            all_story_estimations.append(pts)

            is_story = bool(re.search(r"\b(story|r[eé]cit|user\s+story)\b", itype_name, re.IGNORECASE))
            if is_story:
                story_total += 1
                if has_ac:
                    story_ac_ok += 1
                if pts is not None and pts > 0:
                    story_est_ok += 1

    if mode == "Kanban" and done_recent_count == 0 and issues:
        cadence_score = max(0, cadence_score - 10)

    # --- Pure Percentile Distribution for Cycle Time & Aging WIP ---
    has_sufficient_history = (len(cycle_days_list) >= 5)
    sorted_cycles = sorted(cycle_days_list)

    if sorted_cycles:
        p50_cycle = round(statistics.median(sorted_cycles), 1)
        p85_cycle = round(sorted_cycles[int(0.85 * (len(sorted_cycles) - 1))], 1)
        p95_cycle = round(sorted_cycles[int(0.95 * (len(sorted_cycles) - 1))], 1)
    else:
        p50_cycle = None
        p85_cycle = None
        p95_cycle = None

    median_lead = round(statistics.median(lead_days_list), 1) if lead_days_list else None

    # Classify Aging WIP against pure percentiles (strictly P85 and P95, zero dead zones)
    aging_drag_wip: List[Dict[str, Any]] = []
    zombie_wip: List[Dict[str, Any]] = []

    for item in active_wip_items:
        age = item["age_days"]
        if has_sufficient_history and p50_cycle is not None and p85_cycle is not None:
            if age > p85_cycle:
                aging_drag_wip.append(item)
            if p95_cycle is not None and age > p95_cycle:
                zombie_wip.append(item)
        else:
            # Baseline SLA cold-start fallback when < 5 completed issues exist
            if age > 7:
                aging_drag_wip.append(item)
            if age > 21:
                zombie_wip.append(item)

    # --- Flow Score (25 pts) ---
    flow_score = 25
    if p50_cycle is not None:
        if p50_cycle > 12:
            flow_score -= 8
        elif p50_cycle > 5:
            flow_score -= 4

    if len(aging_drag_wip) >= 5:
        flow_score -= 8
    elif len(aging_drag_wip) >= 2:
        flow_score -= 4

    if len(chronic_blockers) >= 3:
        flow_score -= 6
    elif len(chronic_blockers) >= 1:
        flow_score -= 3

    if len(breached_due) >= 4:
        flow_score -= 5
    elif len(breached_due) >= 1:
        flow_score -= 2

    flow_score = max(0, flow_score)

    # --- Generic Issue Mix & Failure Demand Score (20 pts) ---
    mix_score = 20
    defect_count = sum(cnt for itype, cnt in type_counts.items() if type_categories.get(itype) == IssueHierarchyTier.DEFECT)
    standard_count = sum(cnt for itype, cnt in type_counts.items() if type_categories.get(itype) == IssueHierarchyTier.STANDARD)
    total_deliverables = defect_count + standard_count

    # Generic Failure Demand formula: Defect Count / Total Standard Delivery Items
    bug_ratio = round((defect_count / total_deliverables) * 100, 1) if total_deliverables > 0 else 0.0
    orphan_pct = round(((total_non_sub - non_sub_parent_ok) / total_non_sub) * 100, 1) if total_non_sub > 0 else 0.0

    if bug_ratio > 35:
        mix_score -= 10
    elif bug_ratio > 20:
        mix_score -= 5
    if orphan_pct > 35:
        mix_score -= 6
    elif orphan_pct > 15:
        mix_score -= 3
    mix_score = max(0, mix_score)

    # --- Backlog & Ticket Craft Score (30 pts) ---
    craft_score = 30
    desc_pct = round((desc_ok / total_non_sub) * 100, 1) if total_non_sub > 0 else 0.0
    ac_pct = round((story_ac_ok / story_total) * 100, 1) if story_total > 0 else 0.0

    uses_estimation = any(p is not None for p in all_story_estimations)
    est_pct = round((story_est_ok / story_total) * 100, 1) if (story_total > 0 and uses_estimation) else 100.0
    stale_pct = round((stale_backlog_count / open_todo_count) * 100, 1) if open_todo_count > 0 else 0.0

    if desc_pct < 65:
        craft_score -= 9
    elif desc_pct < 85:
        craft_score -= 4

    if story_total > 0:
        if ac_pct < 55:
            craft_score -= 9
        elif ac_pct < 80:
            craft_score -= 4
        if uses_estimation:
            if est_pct < 60:
                craft_score -= 6
            elif est_pct < 85:
                craft_score -= 3

    if stale_pct > 40:
        craft_score -= 6
    elif stale_pct > 20:
        craft_score -= 3
    craft_score = max(0, craft_score)

    total_score = cadence_score + flow_score + mix_score + craft_score
    tier = (
        "HIGH-PERFORMING"
        if total_score >= 85
        else "HEALTHY / FRICTION"
        if total_score >= 70
        else "AT-RISK"
        if total_score >= 50
        else "CRITICAL"
    )

    return {
        "project": project_key,
        "mode": mode,
        "score": total_score,
        "tier": tier,
        "dimension_scores": {
            "cadence": cadence_score,
            "flow": flow_score,
            "issue_mix": mix_score,
            "ticket_craft": craft_score,
        },
        "metrics": {
            "issues_analyzed": len(issues),
            "done_in_window": done_recent_count,
            "cancelled_in_window": cancelled_count,
            "reopened_count": reopened_count,
            "direct_to_done_count": direct_to_done_count,
            "overdue_sprints": overdue_sprints,
            "missing_sprint_goals": missing_goal_sprints,
            "median_cycle_days": p50_cycle,
            "p50_cycle_days": p50_cycle,
            "p85_cycle_days": p85_cycle,
            "p95_cycle_days": p95_cycle,
            "median_lead_days": median_lead,
            "aging_wip_count": len(aging_drag_wip),
            "aging_wip_samples": aging_drag_wip[:5],
            "zombie_wip_count": len(zombie_wip),
            "chronic_blockers_count": len(chronic_blockers),
            "chronic_blockers_samples": chronic_blockers[:5],
            "breached_due_dates_count": len(breached_due),
            "breached_due_samples": breached_due[:5],
            "issue_type_counts": type_counts,
            "issue_type_categories": type_categories,
            "defect_count": defect_count,
            "standard_count": standard_count,
            "bug_ratio_pct": bug_ratio,
            "orphan_pct": orphan_pct,
            "description_ok_pct": desc_pct,
            "acceptance_criteria_pct": ac_pct,
            "estimated_stories_pct": est_pct if uses_estimation else None,
            "estimation_model": "Story Points" if uses_estimation else "Throughput (#NoEstimates)",
            "stale_backlog_pct": stale_pct,
            "has_sufficient_history": has_sufficient_history,
        },
    }


def render_table(report: Dict[str, Any]) -> str:
    lines: List[str] = [
        "=" * 112,
        f"FLOW RADAR — MULTI-SQUAD HEALTH DIAGNOSTIC (Last {report['days']} Days)",
        "=" * 112,
        f"Source: {report['source']} | Squads Analyzed: {len(report['squads'])}",
        "-" * 112,
    ]
    headers = ["SQUAD", "MODE", "SCORE", "TIER", "CAD/25", "FLOW/25", "MIX/20", "CRAFT/30", "FAIL DEMAND", "AGING WIP", "BLOCKERS"]
    rows: List[List[str]] = []
    for sq in report["squads"]:
        ds = sq["dimension_scores"]
        m = sq["metrics"]
        rows.append([
            sq["project"],
            sq["mode"],
            f"{sq['score']}/100",
            sq["tier"][:15],
            str(ds["cadence"]),
            str(ds["flow"]),
            str(ds["issue_mix"]),
            str(ds["ticket_craft"]),
            f"{m['bug_ratio_pct']}%",
            str(m["aging_wip_count"]),
            str(m["chronic_blockers_count"]),
        ])

    widths = [max(len(headers[i]), max((len(r[i]) for r in rows), default=0)) for i in range(len(headers))]

    def fmt(cols: Sequence[str]) -> str:
        return " | ".join(col.ljust(widths[i]) for i, col in enumerate(cols))

    lines.append(fmt(headers))
    lines.append("-+-".join("-" * w for w in widths))
    for r in rows:
        lines.append(fmt(r))

    lines.append("-" * 112)
    lines.append("PER-SQUAD COACHING SIGNALS:")
    for sq in report["squads"]:
        m = sq["metrics"]
        est_info = f"Est: {m['estimated_stories_pct']}%" if m.get("estimated_stories_pct") is not None else "Model: Throughput"
        hist_note = "(Baseline SLA)" if not m.get("has_sufficient_history") else "(P85 Percentile)"
        lines.append(
            f"  [{sq['project']}] Done({report['days']}d): {m['done_in_window']} (Cancelled: {m['cancelled_in_window']}) | "
            f"P50: {m['p50_cycle_days']}d | P85: {m['p85_cycle_days']}d {hist_note} | "
            f"Desc>=80c: {m['description_ok_pct']}% | AC: {m['acceptance_criteria_pct']}% | "
            f"{est_info} | Stale Backlog: {m['stale_backlog_pct']}%"
        )
        if m["overdue_sprints"]:
            ov = ", ".join(f"{o['name']} (+{o['overdue_days']}d)" for o in m["overdue_sprints"])
            lines.append(f"      ! Overdue Sprints : {ov}")
        if m["aging_wip_samples"]:
            aw = ", ".join(f"{a['key']} ({a['status']}, {a['age_days']}d)" for a in m["aging_wip_samples"])
            lines.append(f"      ! Aging WIP (>P85): {aw}")
        if m["chronic_blockers_samples"]:
            cb = ", ".join(f"{b['key']} ({b.get('reason', b['status'])})" for b in m["chronic_blockers_samples"])
            lines.append(f"      ! Chronic Blockers: {cb}")
        if m["breached_due_samples"]:
            lines.append(f"      ! Breached Dates  : {', '.join(m['breached_due_samples'])}")
    lines.append("=" * 112)
    return "\n".join(lines)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="squad_health_radar.py",
        description="Compute Macro & Micro Engineering Flow metrics across Jira squads (live API or JSON snapshot).",
    )
    parser.add_argument("--projects", default="", help="Comma-separated Jira project keys (e.g. BOP,HDG,SO40).")
    parser.add_argument("--input", default="", help="Optional path to exported JSON snapshot (offline / TWG mode).")
    parser.add_argument("--days", type=int, default=30, help="Lookback window in days (default: 30).")
    parser.add_argument("--min-score", type=int, default=70, help="Minimum healthy squad score (default: 70).")
    parser.add_argument("--format", choices=["table", "json"], default="table", help="Output format (default: table).")
    args = parser.parse_args(argv if argv is not None else sys.argv[1:])

    try:
        squad_reports: List[Dict[str, Any]] = []
        source_label = ""

        if args.input:
            in_path = Path(args.input).resolve()
            if not in_path.is_file():
                print(f"ERROR: Input JSON file not found: {args.input}", file=sys.stderr)
                return 2
            raw = json.loads(in_path.read_text(encoding="utf-8"))
            source_label = f"JSON ({in_path.name})"
            squads_data = raw.get("squads") if isinstance(raw, dict) else None
            if isinstance(squads_data, list):
                for sq in squads_data:
                    squad_reports.append(
                        analyze_squad(
                            project_key=str(sq.get("project", "UNKNOWN")),
                            mode=str(sq.get("mode", "Unknown")),
                            sprints=sq.get("sprints") or [],
                            issues=sq.get("issues") or [],
                            days=args.days,
                        )
                    )
            else:
                issues = raw.get("issues", []) if isinstance(raw, dict) else (raw if isinstance(raw, list) else [])
                sprints = raw.get("sprints", []) if isinstance(raw, dict) else []
                squad_reports.append(
                    analyze_squad(
                        project_key=args.projects or "SNAPSHOT",
                        mode="Unknown",
                        sprints=sprints,
                        issues=issues,
                        days=args.days,
                    )
                )
        else:
            projects = [p.strip().upper() for p in args.projects.split(",") if p.strip()]
            if not projects:
                discovered = discover_projects_from_portfolio(Path.cwd())
                if discovered:
                    projects = discovered
                else:
                    print(
                        "ERROR: Provide --projects KEY1,KEY2 or --input <snapshot.json>, "
                        "or define projects in .agents/squad-portfolio.md.",
                        file=sys.stderr,
                    )
                    return 2
            email = os.environ.get("JIRA_EMAIL", "").strip()
            token = os.environ.get("JIRA_API_TOKEN", "").strip()
            base_url = os.environ.get("JIRA_BASE_URL", DEFAULT_JIRA_BASE_URL).strip() or DEFAULT_JIRA_BASE_URL
            if not email or not token:
                print(
                    "ERROR: Missing JIRA_EMAIL / JIRA_API_TOKEN env vars for live Jira API mode.\n"
                    "Set them in your environment or pass --input <snapshot.json>.",
                    file=sys.stderr,
                )
                return 2
            source_label = base_url
            client = JiraAgileClient(base_url=base_url, email=email, token=token)
            client.discover_fields()
            for pkey in projects:
                mode, sprints = client.fetch_project_boards_and_sprints(pkey)
                issues = client.fetch_project_issues(pkey, days=args.days)
                squad_reports.append(
                    analyze_squad(
                        pkey,
                        mode,
                        sprints,
                        issues,
                        args.days,
                        client.discovered_estimation_field,
                        client.discovered_sprint_field,
                        client.discovered_flagged_field,
                    )
                )

        report = {
            "generated_at": utc_today().isoformat(),
            "source": source_label,
            "days": args.days,
            "squads": squad_reports,
        }

        if args.format == "json":
            print(json.dumps(report, indent=2, ensure_ascii=False))
        else:
            print(render_table(report))

        at_risk = any(s["score"] < args.min_score for s in squad_reports)
        return 1 if at_risk else 0

    except (RuntimeError, ValueError, json.JSONDecodeError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
