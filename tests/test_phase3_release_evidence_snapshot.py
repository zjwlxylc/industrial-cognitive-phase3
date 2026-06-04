import json
import subprocess
import sys
from pathlib import Path

import pytest

from scripts.phase3_release_evidence_snapshot import build_release_evidence_snapshot, collect_git_status


FIXTURE_DIR = Path("tests/fixtures/phase3_release_evidence")


def _serialized(snapshot: dict) -> str:
    return json.dumps(snapshot, sort_keys=True)


def test_snapshot_contains_required_release_evidence_keys() -> None:
    required_keys = set(json.loads((FIXTURE_DIR / "expected_minimal_snapshot_keys.json").read_text()))

    snapshot = build_release_evidence_snapshot(
        Path("."),
        git_head="abc123",
        git_status_lines=[],
        generated_at="2026-06-02T00:00:00Z",
    )

    assert required_keys.issubset(snapshot.keys())
    assert snapshot["phase_scope"] == "Phase 3.5 release evidence snapshot automation"
    assert snapshot["generated_at"] == "2026-06-02T00:00:00Z"
    assert snapshot["git_head"] == "abc123"
    assert snapshot["git_status"]["status_clean"] is True
    assert snapshot["governance_gate"]["passed"] is True
    assert snapshot["drift_scan"]["passed"] is True
    assert snapshot["default_tests_call_real_provider"] is False
    assert snapshot["rollback_target"] == "v0.2.0-phase2-complete"


def test_snapshot_records_dirty_git_status_without_blocking_generation() -> None:
    dirty_example = json.loads((FIXTURE_DIR / "dirty_status_example.json").read_text())

    snapshot = build_release_evidence_snapshot(
        Path("."),
        git_head="abc123",
        git_status_lines=dirty_example["short"],
        generated_at="2026-06-02T00:00:00Z",
    )

    assert snapshot["git_status"] == dirty_example


def test_collect_git_status_preserves_short_status_columns(monkeypatch: pytest.MonkeyPatch) -> None:
    class Completed:
        stdout = " M README.md\n?? docs/new_snapshot.md\n"

    def fake_run(*args: object, **kwargs: object) -> Completed:
        return Completed()

    monkeypatch.setattr(subprocess, "run", fake_run)

    status = collect_git_status(Path("."))

    assert status["status_clean"] is False
    assert status["short"] == [" M README.md", "?? docs/new_snapshot.md"]


def test_snapshot_excludes_raw_provider_payloads_and_secret_fields() -> None:
    snapshot = build_release_evidence_snapshot(
        Path("."),
        git_head="abc123",
        git_status_lines=[],
        generated_at="2026-06-02T00:00:00Z",
    )

    serialized = _serialized(snapshot).lower()
    blocked_terms = [
        "raw_prompt",
        "raw prompt",
        "raw_response",
        "raw response",
        "api_key",
        "authorization header",
        "authorization:",
    ]
    for term in blocked_terms:
        assert term not in serialized


def test_cli_writes_snapshot_json_to_stdout() -> None:
    completed = subprocess.run(
        [sys.executable, "scripts/phase3_release_evidence_snapshot.py"],
        check=True,
        capture_output=True,
        text=True,
    )

    payload = json.loads(completed.stdout)
    assert payload["phase_scope"] == "Phase 3.5 release evidence snapshot automation"
    assert payload["default_tests_call_real_provider"] is False
    assert "python -m pytest -q" in payload["verification_commands"]


def test_cli_writes_snapshot_json_to_output_file(tmp_path: Path) -> None:
    output_path = tmp_path / "snapshot.json"

    completed = subprocess.run(
        [
            sys.executable,
            "scripts/phase3_release_evidence_snapshot.py",
            "--output",
            str(output_path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )

    assert completed.stdout == ""
    payload = json.loads(output_path.read_text(encoding="utf-8"))
    assert payload["phase_scope"] == "Phase 3.5 release evidence snapshot automation"
