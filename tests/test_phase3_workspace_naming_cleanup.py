from pathlib import Path


NEW_WORKSPACE_NAME = "industrial-cognitive-phase3"
OLD_WORKSPACE_NAME = "industrial-cognitive-phase2"
PHASE3_9_DOC = Path("docs/phase3_9_workspace_naming_cleanup.md")
PHASE3_9_PLAN = Path("docs/superpowers/plans/2026-06-03-phase3-9-workspace-naming-cleanup.md")


def test_phase3_9_runs_from_renamed_workspace() -> None:
    assert Path.cwd().name == NEW_WORKSPACE_NAME
    assert not (Path.cwd().parent / OLD_WORKSPACE_NAME).exists()


def test_phase3_9_cleanup_record_documents_rename_and_boundaries() -> None:
    text = PHASE3_9_DOC.read_text(encoding="utf-8")

    required_phrases = [
        "Phase 3.9 Workspace Naming Cleanup",
        "industrial-cognitive-phase2",
        "industrial-cognitive-system",
        "industrial-cognitive-phase3",
        "git mv industrial-cognitive-phase2 industrial-cognitive-system",
        "actual workspace directory rename",
        "Phase 4 can start from the renamed workspace",
        "No runtime/provider/API/frontend behavior changed.",
        "default_tests_call_real_provider=false",
        "No real CNC/PLC/SCADA integration.",
        "No automatic shutdown.",
        "No automatic machining-parameter changes.",
        "No OPC-UA/MQTT.",
        "No MES/ERP/CMMS.",
        "No LangGraph.",
        "No new provider adapter or provider execution path.",
        "No retry/background provider call.",
    ]
    for phrase in required_phrases:
        assert phrase in text


def test_phase3_9_active_docs_reference_renamed_workspace() -> None:
    active_docs = [
        Path("README.md"),
        Path("docs/phase2_roadmap.md"),
        Path("docs/phase3_8_final_handoff_and_workspace_naming_cleanup.md"),
        Path("docs/provider_runbook.md"),
        Path("docs/safety_boundaries.md"),
        Path("docs/migration_log.md"),
    ]

    for path in active_docs:
        text = path.read_text(encoding="utf-8")
        assert "docs/phase3_9_workspace_naming_cleanup.md" in text
        assert NEW_WORKSPACE_NAME in text


def test_phase3_9_plan_exists() -> None:
    text = PHASE3_9_PLAN.read_text(encoding="utf-8")

    assert "Phase 3.9 Workspace Naming Cleanup Implementation Plan" in text
    assert "git mv industrial-cognitive-phase2 industrial-cognitive-system" in text
    assert "No runtime/provider/API/frontend behavior changed." in text
