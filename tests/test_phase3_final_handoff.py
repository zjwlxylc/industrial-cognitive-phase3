from pathlib import Path


HANDOFF_DOC = Path("docs/phase3_8_final_handoff_and_workspace_naming_cleanup.md")
PLAN_DOC = Path("docs/superpowers/plans/2026-06-03-phase3-8-final-handoff-and-workspace-naming-cleanup.md")


def test_phase3_8_final_handoff_records_phase_closeout_and_limits() -> None:
    text = HANDOFF_DOC.read_text(encoding="utf-8")

    required_phrases = [
        "Phase 3.8 Final Handoff And Workspace Naming Cleanup Plan",
        "Phase 3 is closed as a governance and readiness phase.",
        "What Phase 3 Proved",
        "What Phase 3 Did Not Prove",
        "Workspace Naming Cleanup Plan",
        "No directory rename is performed by Phase 3.8.",
        "historical `industrial-cognitive-phase2` directory naming debt",
        "Phase 4 Entry Criteria",
        "default_tests_call_real_provider=false",
        "docs/phase3_6_release_evidence_closeout.md",
        "docs/phase3_6_release_evidence_snapshot.json",
        "docs/phase3_7_deferred_decisions_register.md",
        "docs/phase3_entry_questions.md",
        "docs/provider_runbook.md",
        "docs/safety_boundaries.md",
        "not an approval record",
        "not a production safety proof",
        "does not approve provider expansion",
        "does not approve industrial-system access",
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


def test_phase3_8_handoff_is_referenced_from_project_handoff_documents() -> None:
    references = [
        Path("README.md"),
        Path("docs/phase2_roadmap.md"),
        Path("docs/provider_runbook.md"),
        Path("docs/safety_boundaries.md"),
        Path("docs/migration_log.md"),
        Path("docs/phase3_7_deferred_decisions_register.md"),
    ]

    for path in references:
        text = path.read_text(encoding="utf-8")
        assert "docs/phase3_8_final_handoff_and_workspace_naming_cleanup.md" in text
        assert "Phase 3.8" in text


def test_phase3_8_implementation_plan_exists() -> None:
    text = PLAN_DOC.read_text(encoding="utf-8")

    assert "Phase 3.8 Final Handoff And Workspace Naming Cleanup Implementation Plan" in text
    assert "docs/phase3_8_final_handoff_and_workspace_naming_cleanup.md" in text
    assert "No directory rename is performed by Phase 3.8." in text
