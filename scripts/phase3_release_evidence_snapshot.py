from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.phase3_governance_gate_check import run_governance_gate


SNAPSHOT_REQUIRED_KEYS = [
    "phase_scope",
    "generated_at",
    "git_head",
    "git_status",
    "governance_gate",
    "drift_scan",
    "fixture_feedback_hash",
    "default_tests_call_real_provider",
    "sensitive_scan_command",
    "verification_commands",
    "rollback_target",
    "safety_boundary_summary",
]

SENSITIVE_SCAN_COMMAND = (
    r'rg -n "sk-[A-Za-z0-9_-]{20,}|Bearer\s+[A-Za-z0-9._-]{10,}|Authorization\s*:" .'
)

VERIFICATION_COMMANDS = [
    "python -m pytest -q",
    r"node --check backend\app\static\app.js",
    r"Get-FileHash -Algorithm SHA256 fixtures\current_snapshot\feedback\interactive_feedback_records.json",
    SENSITIVE_SCAN_COMMAND,
    "python scripts/phase3_governance_gate_check.py",
    "python scripts/phase3_governance_gate_check.py --scan-docs docs --format json",
    "python scripts/phase3_release_evidence_snapshot.py",
]

FIXTURE_FEEDBACK_PATH = Path("fixtures/current_snapshot/feedback/interactive_feedback_records.json")

SAFETY_BOUNDARY_SUMMARY = [
    "No real CNC/PLC/SCADA integration.",
    "No automatic shutdown.",
    "No automatic machining-parameter changes.",
    "No OPC-UA/MQTT.",
    "No MES/ERP/CMMS.",
    "No LangGraph.",
    "No new provider adapter or provider execution path.",
    "No new API, frontend feature, retry, background provider call, work-order system, or permission system.",
    "Default tests must not call a real provider.",
    "Snapshot is evidence only, not an approval record or production safety system.",
]


def _utc_now() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _run_git(repo_root: Path, args: list[str]) -> str:
    completed = subprocess.run(
        ["git", "-C", str(repo_root), *args],
        check=True,
        capture_output=True,
        text=True,
    )
    return completed.stdout.rstrip("\r\n")


def compute_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def collect_git_status(repo_root: Path) -> dict:
    lines = _run_git(repo_root, ["status", "--short"]).splitlines()
    return {
        "status_clean": not lines,
        "short": lines,
    }


def _collect_git_head(repo_root: Path) -> str:
    return _run_git(repo_root, ["rev-parse", "HEAD"])


def build_release_evidence_snapshot(
    repo_root: Path,
    *,
    git_status_lines: list[str] | None = None,
    git_head: str | None = None,
    generated_at: str | None = None,
) -> dict:
    repo_root = repo_root.resolve()
    gate_result = run_governance_gate(repo_root, scan_paths=[repo_root / "docs"])
    drift_scan = gate_result.get("drift_scan") or {
        "passed": False,
        "failures": ["drift scan did not run"],
        "scanned_documents": [],
    }
    status_lines = git_status_lines if git_status_lines is not None else collect_git_status(repo_root)["short"]

    return {
        "phase_scope": "Phase 3.5 release evidence snapshot automation",
        "generated_at": generated_at or _utc_now(),
        "git_head": git_head or _collect_git_head(repo_root),
        "git_status": {
            "status_clean": not status_lines,
            "short": status_lines,
        },
        "governance_gate": {
            "passed": gate_result["passed"],
            "missing_documents": gate_result["missing_documents"],
            "boundary_failures": gate_result["boundary_failures"],
            "approval_record": gate_result["approval_record"],
        },
        "drift_scan": drift_scan,
        "fixture_feedback_hash": {
            "path": str(FIXTURE_FEEDBACK_PATH),
            "sha256": compute_sha256(repo_root / FIXTURE_FEEDBACK_PATH),
        },
        "default_tests_call_real_provider": False,
        "sensitive_scan_command": SENSITIVE_SCAN_COMMAND,
        "verification_commands": VERIFICATION_COMMANDS,
        "rollback_target": "v0.2.0-phase2-complete",
        "safety_boundary_summary": SAFETY_BOUNDARY_SUMMARY,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate a Phase 3.5 release evidence snapshot.")
    parser.add_argument("--repo-root", default=".", help="Project root to inspect.")
    parser.add_argument("--output", help="Optional JSON output path. Defaults to stdout.")
    args = parser.parse_args(argv)

    snapshot = build_release_evidence_snapshot(Path(args.repo_root))
    payload = json.dumps(snapshot, indent=2, sort_keys=True)

    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(payload + "\n", encoding="utf-8")
    else:
        print(payload)
    return 0


if __name__ == "__main__":
    sys.exit(main())
