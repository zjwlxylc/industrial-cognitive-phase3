from pathlib import Path


REGISTER_DOC = Path("docs/phase3_7_deferred_decisions_register.md")


def test_phase3_7_register_records_deferred_decision_fields_and_boundaries() -> None:
    text = REGISTER_DOC.read_text(encoding="utf-8")

    required_phrases = [
        "Phase 3.7 Deferred Decisions Register",
        "Deferred decision does not equal approval.",
        "default_tests_call_real_provider=false",
        "decision_id",
        "topic",
        "current_status",
        "why_deferred",
        "required_owner",
        "required_approval",
        "safety_boundary",
        "next_phase_candidate",
        "evidence_reference",
        "blocked_pending_approval",
        "retries / retry policy",
        "rate limits",
        "provider security",
        "prompt/response retention",
        "metadata retention",
        "dashboard metrics",
        "roles and permissions",
        "work-order boundary",
        "MES/ERP/CMMS boundary",
        "OPC-UA/MQTT boundary",
        "CNC/PLC/SCADA boundary",
        "real provider expansion boundary",
        "production safety proof boundary",
        "Phase 4 entry criteria",
        "docs/phase3_entry_questions.md",
        "docs/phase3_2_entry_questions_resolution_matrix.md",
        "docs/phase3_6_release_evidence_closeout.md",
        "docs/phase3_6_release_evidence_snapshot.json",
        "No real CNC/PLC/SCADA integration.",
        "No automatic shutdown.",
        "No automatic machining-parameter changes.",
        "No OPC-UA/MQTT.",
        "No MES/ERP/CMMS.",
        "No LangGraph.",
        "No new provider adapter or provider execution path.",
        "No new API or frontend feature.",
        "No retry/background provider call.",
        "No complex work-order or complex permission system.",
        "LLM/Agent does not participate in deterministic anomaly detection or final safety review.",
    ]
    for phrase in required_phrases:
        assert phrase in text


def test_phase3_7_register_is_referenced_from_handoff_documents() -> None:
    references = [
        Path("README.md"),
        Path("docs/phase2_roadmap.md"),
        Path("docs/phase3_entry_questions.md"),
        Path("docs/phase3_2_entry_questions_resolution_matrix.md"),
        Path("docs/provider_runbook.md"),
        Path("docs/safety_boundaries.md"),
        Path("docs/migration_log.md"),
    ]

    for path in references:
        text = path.read_text(encoding="utf-8")
        assert "docs/phase3_7_deferred_decisions_register.md" in text
        assert "Phase 3.7" in text
