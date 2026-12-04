#!/usr/bin/env python3
"""
test_plugin.py — Comprehensive validation suite for flow-atelier plugin.
"""

import json
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = ROOT / "scripts"
SIDECAR_DIR = ROOT / "sidecars" / "flow-ui"


def test_plugin_json_schema():
    manifest_path = ROOT / "plugin.json"
    assert manifest_path.is_file(), "Missing plugin.json"
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert data["name"] == "flow-atelier"
    assert "displayName" in data
    assert "description" in data
    assert "skills" in data and len(data["skills"]) > 0
    print("PASS: test_plugin_json_schema")


def test_generate_squad_communication():
    for aud in ["po", "techlead", "squad", "tribe"]:
        for ch in ["email", "slack", "teams"]:
            cmd = [
                sys.executable,
                str(SCRIPTS_DIR / "generate_squad_communication.py"),
                "--project", "BOP",
                "--audience", aud,
                "--channel", ch,
                "--format", "json",
            ]
            proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
            assert proc.returncode == 0, f"Failed for {aud}/{ch}: {proc.stderr}"
            res = json.loads(proc.stdout)
            assert "subject" in res and len(res["subject"]) > 5
            assert "body" in res and len(res["body"]) > 20
    print("PASS: test_generate_squad_communication")


def test_sidecar_server():
    server_script = SIDECAR_DIR / "server.py"
    port = 5493
    env = dict(sys.modules["os"].environ, ANTIGRAVITY_SIDECAR_WEB_PORT=str(port))
    proc = subprocess.Popen([sys.executable, str(server_script)], env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    time.sleep(1.2)
    try:
        # 1. Test /api/health
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/health", timeout=3) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            assert data["status"] == "ok"

        # 2. Test /api/history/clear to ensure fresh start
        req_clear = urllib.request.Request(
            f"http://127.0.0.1:{port}/api/history/clear",
            data=b"{}",
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req_clear, timeout=3) as resp:
            clear_res = json.loads(resp.read().decode("utf-8"))
            assert clear_res["status"] == "ok"
            assert clear_res["squads"] == {}

        # 3. Test /api/squads when fresh (Empty State)
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/squads", timeout=3) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            assert "squads" in data
            assert len(data["squads"]) == 0

        # 4. Test /api/config (GET and POST)
        cfg_payload = {
            "jira_base_url": "https://test-company.atlassian.net",
            "jira_email": "coach@test-company.com",
            "jira_api_token": "secret_token_12345678",
            "default_projects": "CORE,AUTH",
        }
        req_cfg = urllib.request.Request(
            f"http://127.0.0.1:{port}/api/config",
            data=json.dumps(cfg_payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req_cfg, timeout=3) as resp:
            res = json.loads(resp.read().decode("utf-8"))
            assert res["status"] == "ok"
            assert res["config"]["jira_email"] == "coach@test-company.com"
            assert res["config"]["has_token"] is True
            assert "secret" not in res["config"]["token_masked"]  # Token is masked

        # 5. Test /api/scan with offline snapshot
        snapshot_path = ROOT / "skills" / "flow-radar" / "fixtures" / "sample_squad_snapshot.json"
        req_scan = urllib.request.Request(
            f"http://127.0.0.1:{port}/api/scan",
            data=json.dumps({"input": str(snapshot_path)}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req_scan, timeout=5) as resp:
            scan_data = json.loads(resp.read().decode("utf-8"))
            assert scan_data["status"] == "ok"
            assert "BOP" in scan_data["squads"]
            assert "SO40" in scan_data["squads"]

        # 6. Test /api/history (shows previous scan)
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/history", timeout=3) as resp:
            hist = json.loads(resp.read().decode("utf-8"))
            assert "history" in hist
            assert len(hist["history"]) >= 1
            assert hist["history"][0]["squads_count"] >= 2

        # 7. Test /api/history/clear (wipes all back to fresh state)
        with urllib.request.urlopen(req_clear, timeout=3) as resp:
            clear_res2 = json.loads(resp.read().decode("utf-8"))
            assert clear_res2["status"] == "ok"

        # Verify squads are empty again
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/squads", timeout=3) as resp:
            empty_check = json.loads(resp.read().decode("utf-8"))
            assert len(empty_check["squads"]) == 0

        # 8. Test /api/demo (loads sample benchmark only on explicit request)
        req_demo = urllib.request.Request(
            f"http://127.0.0.1:{port}/api/demo",
            data=b"{}",
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req_demo, timeout=3) as resp:
            demo_res = json.loads(resp.read().decode("utf-8"))
            assert demo_res["status"] == "ok"
            assert "BOP" in demo_res["squads"]

        # 9. Clean up after tests by clearing
        with urllib.request.urlopen(req_clear, timeout=3) as resp:
            pass

        print("PASS: test_sidecar_server (full lifecycle: empty state -> config -> scan -> history -> clear -> demo)")
    finally:
        proc.terminate()
        proc.wait(timeout=3)


if __name__ == "__main__":
    test_plugin_json_schema()
    test_generate_squad_communication()
    test_sidecar_server()
    print("ALL PLUGIN TESTS PASSED SUCCESSFULLY!")
