#!/usr/bin/env python3
"""
audit_coaching_report.py — Agile Coaching Report Quality & Blame-Free Auditor.

Zero-dependency Python 3 standard library tool for the `flow-radar` skill.
Verifies that a generated Agile Coaching report satisfies 4 core standards:
  1. EVIDENCE_GROUNDING — Cites concrete Jira ticket keys (e.g., BOP-201) and quantitative metrics (% / days).
  2. BLAME_FREE_TONE    — Flags individual developer shaming, velocity-ranking of people, or accusatory phrasing.
  3. ACTIONABLE_COACHING— Includes open retrospective questions and a bounded coaching experiment.
  4. SECRET_HYGIENE     — Ensures zero Jira API tokens or Basic Auth headers leaked into the report.

Exit Codes:
  0 — Clean coaching report
  1 — Smells detected
  2 — CLI / file error
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Pattern, Sequence

JIRA_KEY_RE: Pattern[str] = re.compile(r"\b[A-Z][A-Z0-9]{1,9}-\d+\b")
METRIC_RE: Pattern[str] = re.compile(r"\b\d+(?:\.\d+)?\s*(?:%|days?|d\b|/100|hours?|h\b)\b", re.IGNORECASE)
QUESTION_RE: Pattern[str] = re.compile(r"\?")
EXPERIMENT_RE: Pattern[str] = re.compile(r"\b(experiment|exp[eé]rimentation|wip\s*<=|next\s+sprint|success\s+signal|action\s+plan)\b", re.IGNORECASE)

BLAME_RE: Pattern[str] = re.compile(
    r"\b(underperforming\s+developer|lazy\s+dev|slowest\s+developer|individual\s+velocity\s+ranking|"
    r"developer\s+leaderboard|fault\s+of\s+\w+|blame\s+\w+|lowest\s+story\s+points\s+per\s+person)\b",
    re.IGNORECASE,
)

SECRET_RE: Pattern[str] = re.compile(
    r"(ATATT3xFfGF0[A-Za-z0-9_\-]{20,}|Authorization:\s*Basic\s+[A-Za-z0-9+/=]{16,})",
    re.IGNORECASE,
)


def audit_report(path: Path) -> Dict[str, Any]:
    text = path.read_text(encoding="utf-8", errors="replace")
    findings: List[Dict[str, str]] = []

    if SECRET_RE.search(text):
        findings.append({"severity": "CRITICAL", "rule": "SH-001", "message": "Leaked Jira credential detected in report."})

    if not JIRA_KEY_RE.search(text):
        findings.append({"severity": "HIGH", "rule": "EG-001", "message": "No concrete Jira ticket keys cited as evidence."})

    if len(METRIC_RE.findall(text)) < 3:
        findings.append({"severity": "HIGH", "rule": "EG-002", "message": "Report lacks quantitative flow/hygiene metrics."})

    bm = BLAME_RE.search(text)
    if bm:
        findings.append({
            "severity": "CRITICAL",
            "rule": "BF-001",
            "message": f"Blame-oriented phrasing detected: '{bm.group(0)}'. Coach the system rather than ranking individuals.",
        })

    if not QUESTION_RE.search(text):
        findings.append({"severity": "MEDIUM", "rule": "AC-001", "message": "Missing open coaching or retrospective questions."})

    if not EXPERIMENT_RE.search(text):
        findings.append({"severity": "MEDIUM", "rule": "AC-002", "message": "Missing a bounded coaching experiment or success signal."})

    return {
        "file": str(path),
        "status": "CLEAN" if not findings else "SMELLS_FOUND",
        "total_findings": len(findings),
        "findings": findings,
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="audit_coaching_report.py", description="Audit an Agile Coaching report.")
    parser.add_argument("target", help="Path to Markdown coaching report.")
    parser.add_argument("--format", choices=["table", "json"], default="table")
    args = parser.parse_args(argv if argv is not None else sys.argv[1:])

    path = Path(args.target).resolve()
    if not path.is_file():
        print(f"ERROR: Report file not found: {args.target}", file=sys.stderr)
        return 2

    res = audit_report(path)
    if args.format == "json":
        print(json.dumps(res, indent=2))
    else:
        print("=" * 88)
        print(f"AGILE COACHING REPORT AUDIT — {res['status']} ({res['total_findings']} findings)")
        print("=" * 88)
        if not res["findings"]:
            print("PASS: Report is evidence-grounded, blame-free, actionable, and secret-safe.")
        else:
            for idx, f in enumerate(res["findings"], start=1):
                print(f"  [{idx}] ({f['severity']} / {f['rule']}) {f['message']}")
        print("=" * 88)

    return 0 if res["total_findings"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
