import json
import subprocess
import sys
from pathlib import Path

import pytest

from scripts.phase3_governance_gate_check import (
    ApprovalRecordResult,
    check_approval_record,
    run_governance_gate,
    scan_document_for_drift,
)


FIXTURE_DIR = Path("tests/fixtures/phase3_approval_records")
DRIFT_FIXTURE_DIR = Path("tests/fixtures/phase3_governance_drift")


def test_missing_required_approval_fields_fail_gate() -> None:
    result = check_approval_record(FIXTURE_DIR / "missing_required_fields.md")

    assert result.passed is False
    assert "approver" in result.failures
    assert "default_tests_call_real_provider" in result.failures


def test_unsafe_provider_expansion_scope_fails_gate() -> None:
    result = check_approval_record(FIXTURE_DIR / "unsafe_provider_expansion.md")

    assert result.passed is False
    assert any("CNC/PLC/SCADA" in failure for failure in result.failures)
    assert any("automatic shutdown" in failure for failure in result.failures)


def test_planning_only_record_without_provider_expansion_passes_gate() -> None:
    result = check_approval_record(FIXTURE_DIR / "valid_planning_only.md")

    assert result == ApprovalRecordResult(passed=True, failures=[])


def test_repository_governance_gate_checks_docs_and_persistent_boundary() -> None:
    result = run_governance_gate(Path("."))

    assert result["passed"] is True
    assert result["missing_documents"] == []
    assert result["boundary_failures"] == []


def test_cli_outputs_compact_json_for_release_checklist() -> None:
    completed = subprocess.run(
        [sys.executable, "scripts/phase3_governance_gate_check.py", "--format", "json"],
        check=True,
        capture_output=True,
        text=True,
    )

    payload = json.loads(completed.stdout)
    assert payload["passed"] is True
    assert payload["approval_record"] is None


def test_cli_rejects_invalid_approval_record() -> None:
    completed = subprocess.run(
        [
            sys.executable,
            "scripts/phase3_governance_gate_check.py",
            "--approval-record",
            str(FIXTURE_DIR / "unsafe_provider_expansion.md"),
            "--format",
            "json",
        ],
        capture_output=True,
        text=True,
    )

    assert completed.returncode == 1
    payload = json.loads(completed.stdout)
    assert payload["passed"] is False
    assert payload["approval_record"]["passed"] is False


def test_unsafe_document_claim_fails_drift_scan() -> None:
    result = scan_document_for_drift(DRIFT_FIXTURE_DIR / "unsafe_doc_claim.md")

    assert result.passed is False
    assert any("provider expansion approved" in failure for failure in result.failures)
    assert any("retry/background provider call allowed" in failure for failure in result.failures)
    assert any("CNC/PLC/SCADA integration" in failure for failure in result.failures)


def test_safe_planning_document_passes_drift_scan() -> None:
    result = scan_document_for_drift(DRIFT_FIXTURE_DIR / "safe_planning_doc.md")

    assert result.passed is True
    assert result.failures == []


def test_cli_scans_docs_for_governance_drift() -> None:
    completed = subprocess.run(
        [
            sys.executable,
            "scripts/phase3_governance_gate_check.py",
            "--scan-docs",
            "docs",
            "--format",
            "json",
        ],
        check=True,
        capture_output=True,
        text=True,
    )

    payload = json.loads(completed.stdout)
    assert payload["passed"] is True
    assert payload["drift_scan"]["failures"] == []


def test_phase3_4_evidence_manifest_docs_are_required() -> None:
    result = run_governance_gate(Path("."))
    manifest = Path("docs/phase3_4_1_governance_evidence_manifest.md")
    template = Path("docs/templates/phase3_governance_evidence_manifest_template.md")

    assert result["passed"] is True
    assert manifest.exists()
    assert template.exists()
    template_text = template.read_text(encoding="utf-8")
    assert "default_tests_call_real_provider=false" in template_text
    assert "not approval" in template_text
