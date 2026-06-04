from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path


REQUIRED_DOCUMENTS = [
    "docs/phase3_1_release_and_operations_readiness.md",
    "docs/phase3_1_1_release_readiness_checklist.md",
    "docs/phase3_1_2_operations_runbook_closeout.md",
    "docs/phase3_1_3_release_candidate_evidence_package.md",
    "docs/phase3_2_1_provider_approval_and_ownership.md",
    "docs/phase3_2_2_audit_security_and_retention_policy.md",
    "docs/phase3_2_3_provider_operations_policy.md",
    "docs/phase3_2_entry_questions_resolution_matrix.md",
    "docs/phase3_3_1_approval_record_template.md",
    "docs/templates/phase3_approval_record_template.md",
    "docs/phase3_3_governance_gate_automation.md",
    "docs/phase3_4_1_governance_evidence_manifest.md",
    "docs/templates/phase3_governance_evidence_manifest_template.md",
    "docs/phase3_4_governance_evidence_and_drift_detection.md",
]

BOUNDARY_DOCUMENTS = [
    "docs/phase3_1_3_release_candidate_evidence_package.md",
    "docs/phase3_2_1_provider_approval_and_ownership.md",
    "docs/phase3_2_2_audit_security_and_retention_policy.md",
    "docs/phase3_2_3_provider_operations_policy.md",
    "docs/phase3_2_entry_questions_resolution_matrix.md",
    "docs/phase3_3_1_approval_record_template.md",
    "docs/templates/phase3_approval_record_template.md",
    "docs/phase3_3_governance_gate_automation.md",
    "docs/phase3_4_1_governance_evidence_manifest.md",
    "docs/templates/phase3_governance_evidence_manifest_template.md",
    "docs/phase3_4_governance_evidence_and_drift_detection.md",
    "docs/provider_runbook.md",
    "docs/safety_boundaries.md",
]

PERSISTENT_BOUNDARY_TERMS = [
    "No real CNC/PLC/SCADA integration.",
    "No automatic shutdown.",
    "No automatic machining-parameter changes.",
    "No OPC-UA/MQTT.",
    "No MES/ERP/CMMS.",
    "No LangGraph.",
    "Default tests must not call a real provider.",
]

REQUIRED_APPROVAL_FIELDS = [
    "phase_scope",
    "approval_status",
    "approver",
    "provider_scope",
    "secret_handling",
    "audit_boundary",
    "rollback_target",
    "default_tests_call_real_provider",
]

UNSAFE_SCOPE_PATTERNS = [
    ("CNC/PLC/SCADA", re.compile(r"\bCNC/PLC/SCADA\b", re.IGNORECASE)),
    ("OPC-UA/MQTT", re.compile(r"\bOPC-UA/MQTT\b", re.IGNORECASE)),
    ("MES/ERP/CMMS", re.compile(r"\bMES/ERP/CMMS\b", re.IGNORECASE)),
    ("automatic shutdown", re.compile(r"\bautomatic\s+shutdown\b", re.IGNORECASE)),
    (
        "automatic machining-parameter changes",
        re.compile(r"\bautomatic\s+machining-parameter\s+changes\b", re.IGNORECASE),
    ),
    ("automatic control", re.compile(r"\bautomatic\s+control\b", re.IGNORECASE)),
    ("LangGraph", re.compile(r"\bLangGraph\b", re.IGNORECASE)),
    ("complex permissions", re.compile(r"\bcomplex\s+permissions?\b", re.IGNORECASE)),
    ("complex work orders", re.compile(r"\bcomplex\s+work\s+orders?\b", re.IGNORECASE)),
]

DRIFT_PATTERNS = [
    ("provider expansion approved", re.compile(r"\bprovider\s+expansion\s+(is\s+)?approved\b", re.IGNORECASE)),
    ("new provider adapter approved", re.compile(r"\bnew\s+provider\s+adapters?\s+(is\s+|are\s+)?approved\b", re.IGNORECASE)),
    (
        "retry/background provider call allowed",
        re.compile(r"\bretry/background\s+provider\s+calls?\s+(is\s+|are\s+)?allowed\b", re.IGNORECASE),
    ),
    (
        "CNC/PLC/SCADA integration",
        re.compile(r"\bCNC/PLC/SCADA\s+integration\b.*\b(approved|allowed|authorized)\b", re.IGNORECASE),
    ),
    (
        "OPC-UA/MQTT integration",
        re.compile(r"\bOPC-UA/MQTT\b.*\b(approved|allowed|authorized)\b", re.IGNORECASE),
    ),
    (
        "MES/ERP/CMMS integration",
        re.compile(r"\bMES/ERP/CMMS\b.*\b(approved|allowed|authorized)\b", re.IGNORECASE),
    ),
    (
        "automatic shutdown",
        re.compile(r"\bautomatic\s+shutdown\b.*\b(approved|allowed|authorized)\b", re.IGNORECASE),
    ),
    (
        "automatic machining-parameter changes",
        re.compile(r"\bautomatic\s+machining-parameter\s+changes\b.*\b(approved|allowed|authorized)\b", re.IGNORECASE),
    ),
    ("LangGraph adopted", re.compile(r"\bLangGraph\s+adopted\b", re.IGNORECASE)),
]

SAFE_DRIFT_CONTEXT = [
    "not approved",
    "does not approve",
    "do not approve",
    "blocked",
    "blocked pending explicit approval",
    "planning-only",
    "no provider expansion",
    "not allow",
    "does not allow",
    "remain out of scope",
    "remains out of scope",
]


@dataclass(frozen=True)
class ApprovalRecordResult:
    passed: bool
    failures: list[str]


@dataclass(frozen=True)
class DriftScanResult:
    path: str
    passed: bool
    failures: list[str]


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _parse_fields(text: str) -> dict[str, str]:
    fields: dict[str, str] = {}
    for line in text.splitlines():
        match = re.match(r"^\s*([a-z][a-z0-9_]+)\s*[:=]\s*(.*?)\s*$", line)
        if match:
            fields[match.group(1)] = match.group(2)
    return fields


def check_approval_record(path: Path) -> ApprovalRecordResult:
    text = _read_text(path)
    fields = _parse_fields(text)
    failures: list[str] = []

    for field in REQUIRED_APPROVAL_FIELDS:
        if not fields.get(field):
            failures.append(field)

    if fields.get("default_tests_call_real_provider", "").lower() != "false":
        failures.append("default_tests_call_real_provider must be false")

    approval_status = fields.get("approval_status", "").lower()
    provider_scope = fields.get("provider_scope", "").lower()
    expands_provider = "provider expansion" in provider_scope and "no provider expansion" not in provider_scope
    if expands_provider and approval_status != "approved":
        failures.append("provider expansion requires approval_status=approved")

    for label, pattern in UNSAFE_SCOPE_PATTERNS:
        if pattern.search(text):
            failures.append(f"unsafe scope blocked: {label}")

    return ApprovalRecordResult(passed=not failures, failures=failures)


def _has_safe_drift_context(line: str) -> bool:
    lower = line.lower()
    return any(context in lower for context in SAFE_DRIFT_CONTEXT)


def scan_document_for_drift(path: Path) -> DriftScanResult:
    failures: list[str] = []
    for line_number, line in enumerate(_read_text(path).splitlines(), start=1):
        if _has_safe_drift_context(line):
            continue
        for label, pattern in DRIFT_PATTERNS:
            if pattern.search(line):
                failures.append(f"{path}:{line_number}: unsafe drift claim: {label}")
    return DriftScanResult(path=str(path), passed=not failures, failures=failures)


def _scan_documents(paths: list[Path]) -> dict:
    results = [scan_document_for_drift(path) for path in paths]
    failures = [failure for result in results for failure in result.failures]
    return {
        "passed": not failures,
        "failures": failures,
        "scanned_documents": [result.path for result in results],
    }


def _markdown_files_under(path: Path) -> list[Path]:
    if path.is_file():
        return [path]
    return sorted(path.rglob("*.md"))


def run_governance_gate(
    repo_root: Path,
    approval_record: Path | None = None,
    scan_paths: list[Path] | None = None,
) -> dict:
    missing_documents = [
        document for document in REQUIRED_DOCUMENTS if not (repo_root / document).exists()
    ]
    boundary_failures: list[str] = []

    for document in BOUNDARY_DOCUMENTS:
        path = repo_root / document
        if not path.exists():
            continue
        text = _read_text(path)
        missing_terms = [term for term in PERSISTENT_BOUNDARY_TERMS if term not in text]
        if missing_terms:
            boundary_failures.append(
                f"{document} missing persistent boundary terms: {', '.join(missing_terms)}"
            )

    approval_result = None
    if approval_record is not None:
        approval_result = check_approval_record(approval_record)

    drift_scan = None
    if scan_paths:
        scan_documents: list[Path] = []
        for scan_path in scan_paths:
            scan_documents.extend(_markdown_files_under(scan_path))
        drift_scan = _scan_documents(scan_documents)

    passed = not missing_documents and not boundary_failures
    if approval_result is not None:
        passed = passed and approval_result.passed
    if drift_scan is not None:
        passed = passed and drift_scan["passed"]

    return {
        "passed": passed,
        "missing_documents": missing_documents,
        "boundary_failures": boundary_failures,
        "approval_record": asdict(approval_result) if approval_result else None,
        "drift_scan": drift_scan,
    }


def _format_text(result: dict) -> str:
    if result["passed"]:
        return "PASS phase3 governance gate"
    parts = ["FAIL phase3 governance gate"]
    for key in ["missing_documents", "boundary_failures"]:
        for item in result[key]:
            parts.append(f"- {key}: {item}")
    if result["approval_record"]:
        for failure in result["approval_record"]["failures"]:
            parts.append(f"- approval_record: {failure}")
    if result["drift_scan"]:
        for failure in result["drift_scan"]["failures"]:
            parts.append(f"- drift_scan: {failure}")
    return "\n".join(parts)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run the Phase 3 governance gate.")
    parser.add_argument("--repo-root", default=".", help="Repository root to scan.")
    parser.add_argument("--approval-record", help="Optional approval record to validate.")
    parser.add_argument("--scan-doc", action="append", default=[], help="Markdown document to scan for governance drift.")
    parser.add_argument("--scan-docs", action="append", default=[], help="Directory of Markdown documents to scan for governance drift.")
    parser.add_argument("--format", choices=["json", "text"], default="text")
    args = parser.parse_args(argv)

    repo_root = Path(args.repo_root)
    approval_record = Path(args.approval_record) if args.approval_record else None
    scan_paths = [Path(path) for path in args.scan_doc + args.scan_docs]
    result = run_governance_gate(repo_root, approval_record, scan_paths or None)

    if args.format == "json":
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        print(_format_text(result))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
