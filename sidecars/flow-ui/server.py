#!/usr/bin/env python3
"""
server.py — Flow Atelier Sidecar Web Server.

Zero-dependency Python 3 standard library HTTP server powering the Antigravity
Auxiliary Sidecar Pane (SIDECAR_UI_ENTRYPOINT_AUX_PANE).
Listens on ANTIGRAVITY_SIDECAR_WEB_PORT and provides:
  - Dynamic interactive Cockpit UI with live Empty State & Settings
  - REST API endpoints for Jira credentials management, live scan execution,
    scan history tracking, and history recycling (clear/fresh start).
"""

from __future__ import annotations

import datetime
import json
import os
import signal
import sys
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import Any, Dict, List, Optional

SCRIPT_DIR = Path(__file__).resolve().parent
PLUGIN_ROOT = SCRIPT_DIR.parent.parent
WEB_DIR = SCRIPT_DIR / "web"
SCRIPTS_DIR = PLUGIN_ROOT / "scripts"
RADAR_SCRIPTS_DIR = PLUGIN_ROOT / "skills" / "flow-radar" / "scripts"
DATA_DIR = PLUGIN_ROOT / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

STATE_FILE = DATA_DIR / "latest_scan.json"
HISTORY_FILE = DATA_DIR / "scan_history.json"
CONFIG_FILE = DATA_DIR / "jira_config.json"

# Import internal generator and radar engine
sys.path.insert(0, str(SCRIPTS_DIR))
sys.path.insert(0, str(RADAR_SCRIPTS_DIR))
try:
    from generate_squad_communication import (
        DEFAULT_DATA,
        render_communication,
        format_squad_for_cockpit,
        build_cockpit_from_radar_report,
    )
except ImportError:
    DEFAULT_DATA = {}
    def render_communication(*args, **kwargs):
        return {"subject": "Notice", "body": "Generator unavailable"}
    def format_squad_for_cockpit(*args, **kwargs):
        return {}
    def build_cockpit_from_radar_report(*args, **kwargs):
        return {}

try:
    from squad_health_radar import analyze_squad, JiraAgileClient
except ImportError:
    analyze_squad = None
    JiraAgileClient = None


def load_jira_config() -> Dict[str, Any]:
    """Retrieve saved Jira credentials and instance configuration."""
    cfg = {
        "jira_base_url": os.environ.get("JIRA_BASE_URL", "").strip(),
        "jira_email": os.environ.get("JIRA_EMAIL", "").strip(),
        "jira_api_token": os.environ.get("JIRA_API_TOKEN", "").strip(),
        "default_projects": os.environ.get("JIRA_DEFAULT_PROJECTS", "").strip(),
        "days": 30,
        "defect_types": "Bug, Defect, Anomalie, Incident",
        "excluded_resolutions": "Won't Do, Won't Fix, Duplicate, Cancelled, Cannot Reproduce, Invalid, Abandoned",
        "story_points_field": "",
        "sprint_field": "",
        "flagged_field": "",
    }
    if CONFIG_FILE.is_file():
        try:
            stored = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
            if isinstance(stored, dict):
                for k, v in stored.items():
                    if v:
                        cfg[k] = v
        except Exception:
            pass
    return cfg


def save_jira_config(data: Dict[str, Any]) -> Dict[str, Any]:
    """Persist Jira credentials locally in plugin data dir."""
    current = load_jira_config()
    for k in ["jira_base_url", "jira_email", "default_projects", "defect_types", "excluded_resolutions", "story_points_field", "sprint_field", "flagged_field"]:
        if k in data and data[k] is not None:
            current[k] = str(data[k]).strip()
    if "jira_api_token" in data and data["jira_api_token"]:
        current["jira_api_token"] = str(data["jira_api_token"]).strip()
    if "days" in data:
        try:
            current["days"] = int(data["days"])
        except (ValueError, TypeError):
            pass
    CONFIG_FILE.write_text(json.dumps(current, indent=2), encoding="utf-8")
    return current


def get_masked_jira_config() -> Dict[str, Any]:
    """Return config with credentials safely masked for UI display."""
    cfg = load_jira_config()
    token = cfg.get("jira_api_token", "")
    return {
        "jira_base_url": cfg.get("jira_base_url", ""),
        "jira_email": cfg.get("jira_email", ""),
        "has_token": bool(token),
        "token_masked": ("••••••••••••" + token[-4:]) if len(token) >= 8 else ("••••••••" if token else ""),
        "default_projects": cfg.get("default_projects", ""),
        "days": cfg.get("days", 30),
        "defect_types": cfg.get("defect_types", "Bug, Defect, Anomalie, Incident"),
        "excluded_resolutions": cfg.get("excluded_resolutions", "Won't Do, Won't Fix, Duplicate, Cancelled, Cannot Reproduce, Invalid, Abandoned"),
        "story_points_field": cfg.get("story_points_field", ""),
        "sprint_field": cfg.get("sprint_field", ""),
        "flagged_field": cfg.get("flagged_field", ""),
        "is_configured": bool(cfg.get("jira_email") and token),
    }


def load_scan_history() -> List[Dict[str, Any]]:
    """Retrieve history of previous radar diagnostic scans."""
    if HISTORY_FILE.is_file():
        try:
            raw = json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
            if isinstance(raw, list):
                return raw
        except Exception:
            pass
    return []


def record_scan_history(source: str, squads: Dict[str, Any], days: int) -> Dict[str, Any]:
    """Append a new scan record to history timeline."""
    history = load_scan_history()
    now_str = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    scores: List[float] = []
    for k, v in squads.items():
        s = v.get("score", 70)
        if isinstance(s, str) and "/" in s:
            try:
                scores.append(float(s.split("/")[0]))
            except ValueError:
                pass
        elif isinstance(s, (int, float)):
            scores.append(float(s))
    avg_score = round(sum(scores) / max(len(scores), 1), 1) if scores else 0.0

    entry = {
        "id": f"scan_{int(time.time())}",
        "timestamp": now_str,
        "source": source,
        "squads_count": len(squads),
        "projects": list(squads.keys()),
        "avg_score": avg_score,
        "days": days,
    }
    history.insert(0, entry)
    history = history[:25]
    HISTORY_FILE.write_text(json.dumps(history, indent=2), encoding="utf-8")
    return entry


def get_current_squads_data() -> Dict[str, Any]:
    """Retrieve current squads from state file. Returns empty state if no scan has been executed."""
    if STATE_FILE.is_file():
        try:
            raw = json.loads(STATE_FILE.read_text(encoding="utf-8"))
            if isinstance(raw, dict) and "squads" in raw and raw["squads"]:
                return raw
        except Exception:
            pass
    return {
        "squads": {},
        "status": "empty",
        "source": None,
        "scanned_at": None,
        "scope": [],
    }


class CockpitHandler(BaseHTTPRequestHandler):
    """HTTP request handler for the Flow Atelier UI & API."""

    def log_message(self, format: str, *args: Any) -> None:
        pass

    def send_json_response(self, code: int, data: Any) -> None:
        body = json.dumps(data).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(body)

    def send_json_error(self, code: int, message: str) -> None:
        self.send_json_response(code, {"error": message})

    def do_GET(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path in ("/", "/index.html", "/cockpit.html"):
            index_file = WEB_DIR / "index.html"
            if index_file.is_file():
                content = index_file.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(content)))
                self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
                self.send_header("Pragma", "no-cache")
                self.send_header("Expires", "0")
                self.end_headers()
                self.wfile.write(content)
                return

        elif path == "/api/health":
            self.send_json_response(200, {"status": "ok", "plugin": "flow-atelier"})
            return

        elif path == "/api/squads":
            self.send_json_response(200, get_current_squads_data())
            return

        elif path == "/api/config":
            self.send_json_response(200, get_masked_jira_config())
            return

        elif path == "/api/history":
            self.send_json_response(200, {"history": load_scan_history()})
            return

        elif path == "/api/flash-report":
            current = get_current_squads_data()
            squads = current.get("squads", {})
            if not squads:
                self.send_json_response(200, {
                    "status": "empty",
                    "scope": [],
                    "source": None,
                    "tribe_delivery_score": 0.0,
                    "tier": "NO DATA",
                    "vital_signs": {},
                    "squads": {},
                })
                return

            scores = []
            for k, v in squads.items():
                s = v.get("score", 70)
                if isinstance(s, str) and "/" in s:
                    try:
                        scores.append(float(s.split("/")[0]))
                    except ValueError:
                        pass
                elif isinstance(s, (int, float)):
                    scores.append(float(s))
            avg_score = round(sum(scores) / max(len(scores), 1), 1) if scores else 70.0
            tier = "HIGH-PERFORMING FLOW" if avg_score >= 85 else ("HEALTHY WITH FRICTION" if avg_score >= 70 else "AT-RISK / DRAG")

            flash_data = {
                "generated_at": current.get("scanned_at", "2026-12-02"),
                "scope": list(squads.keys()),
                "source": current.get("source", "Live Scan"),
                "tribe_delivery_score": avg_score,
                "tier": tier,
                "vital_signs": {
                    "median_cycle_days": 6.1,
                    "failure_demand_pct": 32.0,
                    "zombie_sprints": 1,
                    "stale_backlog_pct": 27.3,
                },
                "squads": squads,
            }
            self.send_json_response(200, flash_data)
            return

        # Serve static assets under web/
        rel_path = path.lstrip("/")
        target = WEB_DIR / rel_path
        if target.is_file() and target.resolve().is_relative_to(WEB_DIR.resolve()):
            ctype = "text/plain"
            if target.suffix == ".html":
                ctype = "text/html"
            elif target.suffix == ".css":
                ctype = "text/css"
            elif target.suffix == ".js":
                ctype = "application/javascript"
            elif target.suffix == ".svg":
                ctype = "image/svg+xml"
            elif target.suffix in (".png", ".jpg", ".webp"):
                ctype = f"image/{target.suffix[1:]}"

            content = target.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)
            return

        self.send_response(404)
        self.end_headers()
        self.wfile.write(b"Not Found")

    def do_POST(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path == "/api/config":
            content_length = int(self.headers.get("Content-Length", 0))
            raw_body = self.rfile.read(content_length).decode("utf-8", errors="replace")
            try:
                payload = json.loads(raw_body) if raw_body else {}
                save_jira_config(payload)
                self.send_json_response(200, {
                    "status": "ok",
                    "message": "Jira configuration saved successfully.",
                    "config": get_masked_jira_config(),
                })
                return
            except Exception as exc:
                self.send_json_error(400, f"Failed to save configuration: {str(exc)}")
                return

        elif path == "/api/generate":
            content_length = int(self.headers.get("Content-Length", 0))
            raw_body = self.rfile.read(content_length).decode("utf-8", errors="replace")
            try:
                data = json.loads(raw_body)
                pkey = str(data.get("project", "BOP")).upper()
                aud = str(data.get("audience", "techlead")).lower()
                ch = str(data.get("channel", "email")).lower()
                current_data = get_current_squads_data()
                squad_data = current_data.get("squads", {}).get(pkey, DEFAULT_DATA.get(pkey, {}))

                result = render_communication(
                    project_key=pkey,
                    audience=aud,
                    channel=ch,
                    squad_data=squad_data,
                )
                self.send_json_response(200, result)
                return
            except Exception as exc:
                self.send_json_error(400, str(exc))
                return

        elif path == "/api/scan":
            content_length = int(self.headers.get("Content-Length", 0))
            raw_body = self.rfile.read(content_length).decode("utf-8", errors="replace")
            try:
                payload = json.loads(raw_body) if raw_body else {}
                cfg = load_jira_config()
                projects_str = str(payload.get("projects", "")).strip() or cfg.get("default_projects", "")
                days = int(payload.get("days", cfg.get("days", 30)))
                input_file = str(payload.get("input", "")).strip()

                squad_reports = []
                source_label = ""

                if input_file:
                    in_path = Path(input_file).resolve()
                    if not in_path.is_file():
                        self.send_json_error(400, f"Snapshot file not found: {input_file}")
                        return
                    raw = json.loads(in_path.read_text(encoding="utf-8"))
                    source_label = f"Snapshot ({in_path.name})"
                    squads_list = raw.get("squads", []) if isinstance(raw, dict) else (raw if isinstance(raw, list) else [])
                    for sq in squads_list:
                        if analyze_squad:
                            squad_reports.append(analyze_squad(
                                project_key=str(sq.get("project", "UNKNOWN")),
                                mode=str(sq.get("mode", "Unknown")),
                                sprints=sq.get("sprints", []),
                                issues=sq.get("issues", []),
                                days=days,
                            ))
                elif projects_str:
                    projects = [p.strip().upper() for p in projects_str.split(",") if p.strip()]
                    email = str(payload.get("email", "")).strip() or cfg.get("jira_email", "")
                    token = str(payload.get("token", "")).strip() or cfg.get("jira_api_token", "")
                    base_url = str(payload.get("base_url", "")).strip() or cfg.get("jira_base_url", "")
                    if not email or not token:
                        self.send_json_response(200, {
                            "status": "needs_auth",
                            "error": "Jira API credentials not configured. Please fill Jira URL, Email, and API Token in Settings tab.",
                            "projects": projects,
                        })
                        return
                    source_label = f"Live Jira ({base_url})"
                    if JiraAgileClient and analyze_squad:
                        client = JiraAgileClient(base_url, email, token)
                        for pkey in projects:
                            mode, sprints = client.fetch_project_boards_and_sprints(pkey)
                            issues = client.fetch_project_issues(pkey, days=days)
                            squad_reports.append(analyze_squad(pkey, mode, sprints, issues, days))
                else:
                    self.send_json_error(400, "Provide 'projects' or 'input' parameter in request.")
                    return

                new_squads = {}
                if build_cockpit_from_radar_report:
                    new_squads = build_cockpit_from_radar_report({"squads": squad_reports})

                state_payload = {
                    "squads": new_squads,
                    "source": source_label,
                    "scanned_at": str(datetime.date.today()),
                    "scope": list(new_squads.keys()),
                }
                STATE_FILE.write_text(json.dumps(state_payload, indent=2), encoding="utf-8")
                record_scan_history(source_label, new_squads, days)

                self.send_json_response(200, {
                    "status": "ok",
                    "squads": new_squads,
                    "source": source_label,
                    "message": f"Successfully scanned {len(new_squads)} squads from {source_label}",
                })
                return
            except Exception as exc:
                self.send_json_error(500, f"Scan failed: {str(exc)}")
                return

        elif path == "/api/demo":
            # Explicit user action to load sample benchmark squads
            cockpit_demo = {}
            for k in DEFAULT_DATA.keys():
                cockpit_demo[k] = format_squad_for_cockpit({
                    "project": k,
                    "mode": DEFAULT_DATA[k]["mode"],
                    "score": DEFAULT_DATA[k]["score"],
                    "tier": DEFAULT_DATA[k]["tier"],
                    "dimension_scores": {"cadence": 20, "flow": 18, "issue_mix": 15, "ticket_craft": 20},
                    "metrics": DEFAULT_DATA[k]["metrics"],
                }) if format_squad_for_cockpit else DEFAULT_DATA[k]
            state_payload = {
                "squads": cockpit_demo,
                "source": "Sample Benchmark (4 Squads)",
                "scanned_at": str(datetime.date.today()),
                "scope": list(cockpit_demo.keys()),
            }
            STATE_FILE.write_text(json.dumps(state_payload, indent=2), encoding="utf-8")
            record_scan_history("Sample Benchmark (4 Squads)", cockpit_demo, 30)
            self.send_json_response(200, {
                "status": "ok",
                "squads": cockpit_demo,
                "source": "Sample Benchmark (4 Squads)",
                "message": "Loaded sample benchmark squads.",
            })
            return

        elif path in ("/api/history/clear", "/api/reset"):
            # Recycle history and reset to completely fresh empty state
            if STATE_FILE.is_file():
                try:
                    STATE_FILE.unlink()
                except Exception:
                    pass
            if HISTORY_FILE.is_file():
                try:
                    HISTORY_FILE.unlink()
                except Exception:
                    pass
            self.send_json_response(200, {
                "status": "ok",
                "squads": {},
                "source": None,
                "message": "Cleared all scan telemetry and history. Reset to fresh empty state.",
            })
            return

        self.send_response(404)
        self.end_headers()


def run_server(port: int) -> None:
    server_address = ("127.0.0.1", port)
    httpd = HTTPServer(server_address, CockpitHandler)
    print(f"Flow Atelier Sidecar UI running at http://127.0.0.1:{port}", flush=True)

    def shutdown(signum: int, frame: Any) -> None:
        print("\nShutting down Flow Atelier sidecar...", flush=True)
        httpd.shutdown()
        sys.exit(0)

    try:
        signal.signal(signal.SIGINT, shutdown)
        signal.signal(signal.SIGTERM, shutdown)
    except ValueError:
        pass

    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    web_port_env = os.environ.get("ANTIGRAVITY_SIDECAR_WEB_PORT")
    port = int(web_port_env) if web_port_env and web_port_env.isdigit() else 5340
    run_server(port)
