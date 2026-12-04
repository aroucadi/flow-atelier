#!/usr/bin/env python3
"""
Flow Atelier — Multi-Harness Partner Registry & Marketplace Packager
Generates standardized distribution packages, SHA256 checksums, and catalog
manifests for:
  1. Google Antigravity Partner Marketplace (antigravity-plugins-partners)
  2. Anthropic Claude Code Plugin Registry (.claude-plugin)
  3. OpenAI Codex & Open Agent Skills Registry (skills.json)
"""

import hashlib
import json
import os
import shutil
import sys
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DIST_DIR = REPO_ROOT / "dist"
REGISTRY_DIR = REPO_ROOT / "registry"


def compute_sha256(filepath: Path) -> str:
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def build_distribution_zip(version: str) -> Path:
    DIST_DIR.mkdir(parents=True, exist_ok=True)
    zip_path = DIST_DIR / f"flow-atelier-{version}.zip"

    # Files & directories to package
    included_entries = [
        "plugin.json",
        "gemini-extension.json",
        ".claude-plugin",
        "AGENTS.md",
        "README.md",
        "LICENSE",
        "CONTRIBUTING.md",
        "assets",
        "scripts",
        "sidecars",
        "skills",
    ]

    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for entry in included_entries:
            src = REPO_ROOT / entry
            if src.is_file():
                zf.write(src, arcname=entry)
            elif src.is_dir():
                for root, dirs, files in os.walk(src):
                    # Filter out unwanted files
                    dirs[:] = [d for d in dirs if d not in [".git", "__pycache__", ".pytest_cache", "data"]]
                    for file in files:
                        if file.endswith((".pyc", ".pyo", ".log")) or file.startswith(".env"):
                            continue
                        fpath = Path(root) / file
                        arcname = fpath.relative_to(REPO_ROOT)
                        zf.write(fpath, arcname=str(arcname))

    return zip_path


def generate_manifests(version: str, sha256_hash: str):
    REGISTRY_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Antigravity Partner Registry Entry (antigravity-plugins-partners)
    antigravity_manifest = {
        "$schema": "https://antigravity.google/schemas/v1/plugin.json",
        "name": "flow-atelier",
        "displayName": "Flow Atelier",
        "version": version,
        "description": "Engineering delivery flow telemetry, systemic bottleneck diagnostics, and blame-free coaching dispatch studio.",
        "category": "Developer Tools",
        "logo": "https://raw.githubusercontent.com/aroucadi/flow-atelier/master/assets/logo.svg",
        "suggestedPrompts": [
            "Open Flow Atelier to review delivery flow across my active Jira squads",
            "Run a Flow Radar diagnostic scan on my active Jira projects",
            "Draft a blame-free engineering intervention for review queue latency"
        ],
        "author": {
            "name": "aroucadi",
            "url": "https://github.com/aroucadi"
        },
        "homepage": "https://github.com/aroucadi/flow-atelier",
        "repository": "https://github.com/aroucadi/flow-atelier",
        "license": "MIT",
        "keywords": [
            "flow",
            "delivery",
            "lean",
            "telemetry",
            "jira",
            "teamwork-graph",
            "flow-metrics",
            "scrum",
            "kanban",
            "sidecar"
        ],
        "source": {
            "type": "git",
            "url": "https://github.com/aroucadi/flow-atelier.git",
            "tag": f"v{version}",
            "sha256": sha256_hash
        }
    }

    antigravity_path = REGISTRY_DIR / "antigravity-partner-entry.json"
    antigravity_path.write_text(json.dumps(antigravity_manifest, indent=2), encoding="utf-8")

    # 2. Claude Code Plugin Registry Entry (.claude-plugin)
    claude_manifest = {
        "name": "flow-atelier",
        "displayName": "Flow Atelier",
        "version": version,
        "description": "Engineering delivery flow telemetry, systemic bottleneck diagnostics, and blame-free coaching dispatch studio.",
        "author": {
            "name": "aroucadi",
            "url": "https://github.com/aroucadi"
        },
        "homepage": "https://github.com/aroucadi/flow-atelier",
        "repository": "https://github.com/aroucadi/flow-atelier",
        "license": "MIT",
        "skills": ["skills/flow-radar"],
        "keywords": ["flow", "delivery", "lean", "telemetry", "jira", "flow-metrics"]
    }

    claude_path = REGISTRY_DIR / "claude-plugin-entry.json"
    claude_path.write_text(json.dumps(claude_manifest, indent=2), encoding="utf-8")

    # 3. OpenAI Codex & Open Agent Skills Registry Entry
    codex_manifest = {
        "name": "flow-radar",
        "plugin": "flow-atelier",
        "version": version,
        "type": "skill",
        "description": "Delivery flow and systemic bottleneck diagnostics for Jira & Atlassian Teamwork Graph.",
        "path": "skills/flow-radar/SKILL.md",
        "repository": "https://github.com/aroucadi/flow-atelier",
        "license": "MIT"
    }

    codex_path = REGISTRY_DIR / "codex-skills-entry.json"
    codex_path.write_text(json.dumps(codex_manifest, indent=2), encoding="utf-8")

    # 4. Master Multi-Harness Submission Package
    submission_bundle = {
        "packageName": "flow-atelier",
        "version": version,
        "releaseTag": f"v{version}",
        "releaseUrl": f"https://github.com/aroucadi/flow-atelier/releases/tag/v{version}",
        "sha256": sha256_hash,
        "registries": {
            "antigravity": {
                "targetMarketplace": "antigravity-plugins-partners",
                "catalogId": "antigravity-plugins-partners/plugin/flow-atelier",
                "entryFile": "registry/antigravity-partner-entry.json"
            },
            "claude": {
                "target": "claude-code-plugins",
                "entryFile": "registry/claude-plugin-entry.json"
            },
            "codex": {
                "target": "codex-agent-skills",
                "entryFile": "registry/codex-skills-entry.json"
            }
        }
    }

    summary_path = REGISTRY_DIR / "submission-summary.json"
    summary_path.write_text(json.dumps(submission_bundle, indent=2), encoding="utf-8")

    return {
        "antigravity": antigravity_path,
        "claude": claude_path,
        "codex": codex_path,
        "summary": summary_path,
    }


def main():
    version = "1.0.0"
    print(f"[*] Packaging Flow Atelier v{version} for Multi-Harness Distribution...")

    zip_file = build_distribution_zip(version)
    sha256_hash = compute_sha256(zip_file)
    print(f"[+] Archive generated: {zip_file.name} ({zip_file.stat().st_size:,} bytes)")
    print(f"[+] SHA256 Checksum:  {sha256_hash}")

    manifests = generate_manifests(version, sha256_hash)
    print(f"[+] Generated Antigravity Partner Registry Entry: {manifests['antigravity'].name}")
    print(f"[+] Generated Claude Code Plugin Entry:           {manifests['claude'].name}")
    print(f"[+] Generated OpenAI Codex Skills Entry:          {manifests['codex'].name}")
    print(f"[+] Master Submission Summary:                   {manifests['summary'].name}")
    print("\n[✔] Ready for Partner Registry Submission across all platforms!")


if __name__ == "__main__":
    main()
