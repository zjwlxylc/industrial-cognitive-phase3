import json
from pathlib import Path


CLOSEOUT_DOC = Path("docs/phase3_6_release_evidence_closeout.md")
SNAPSHOT_JSON = Path("docs/phase3_6_release_evidence_snapshot.json")


def test_phase3_6_closeout_doc_records_evidence_scope_and_limits() -> None:
    text = CLOSEOUT_DOC.read_text(encoding="utf-8")

    required_phrases = [
        "Phase 3.6 Release Evidence Closeout",
        "docs/phase3_6_release_evidence_snapshot.json",
        "python scripts/phase3_release_evidence_snapshot.py --output docs\\phase3_6_release_evidence_snapshot.json",
        "not an approval record",
        "not a production safety system",
        "does not approve provider expansion",
        "does not approve industrial-system access",
        "does not replace actual execution of pytest, node, rg, governance gate, or drift scan",
        "default_tests_call_real_provider=false",
        "No real CNC/PLC/SCADA integration.",
        "No automatic shutdown.",
        "No automatic machining-parameter changes.",
        "No OPC-UA/MQTT.",
        "No MES/ERP/CMMS.",
        "No LangGraph.",
    ]
    for phrase in required_phrases:
        assert phrase in text


def test_phase3_6_snapshot_artifact_contains_required_evidence() -> None:
    payload = json.loads(SNAPSHOT_JSON.read_text(encoding="utf-8"))

    assert payload["phase_scope"] == "Phase 3.5 release evidence snapshot automation"
    assert payload["default_tests_call_real_provider"] is False
    assert payload["governance_gate"]["passed"] is True
    assert payload["drift_scan"]["passed"] is True
    assert payload["fixture_feedback_hash"]["sha256"] == "F9733B88A949D028EABBF1C6F04B055455C8AB959B5F29C5E3D49AF6B8FE8B48"
    assert payload["rollback_target"] == "v0.2.0-phase2-complete"
    assert "python -m pytest -q" in payload["verification_commands"]
    assert "node --check backend\\app\\static\\app.js" in payload["verification_commands"]
    assert "python scripts/phase3_release_evidence_snapshot.py" in payload["verification_commands"]
    assert "status_clean" in payload["git_status"]
    assert isinstance(payload["git_status"]["short"], list)
