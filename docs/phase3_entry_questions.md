# Phase 3 Entry Questions

These Phase 3 entry questions are planning input only. They do not implement
Phase 3.

Phase 3.1 starts with release and operations readiness planning in:

```text
docs/phase3_1_release_and_operations_readiness.md
```

Phase 3.1 does not answer these questions by adding new runtime behavior.

Phase 3.2 classifies these questions in:

```text
docs/phase3_2_entry_questions_resolution_matrix.md
```

The matrix groups questions as answered in Phase 3.2, deferred with reason, or
blocked pending explicit approval. It does not approve provider expansion or
industrial integration.

Phase 3.7 turns the remaining deferred and blocked items into a register:

```text
docs/phase3_7_deferred_decisions_register.md
```

The register is a handoff artifact only. Deferred decision does not equal
approval.

## Governance

- What release-readiness evidence is required after the
  `v0.2.0-phase2-complete` baseline?
- What approval process is required before any broader real-provider operation?
- Who owns provider configuration, secret rotation, and manual smoke approval?
- What audit retention window is acceptable for sanitized provider metadata?
- What rollback process is required if provider output quality regresses?

## Provider Operations

- Should Phase 3 keep manual smoke as the only real-provider execution path?
- If retries are approved, what retry count, timeout, and backoff are allowed?
- Which provider failure codes need operator-facing remediation guidance?
- What rate-limit policy is needed beyond the Phase 2 per-event smoke limit?

## Product Scope

- Which candidate quality review fields should become required, if any?
- Should candidate export audit records be searchable across events?
- Which dashboard metrics help operators without implying production control?
- Which Phase 2 workflows are sufficient for demo-only handoff?

## Security And Compliance

- What security review is required before storing any additional provider
  metadata?
- What evidence proves raw prompts, raw responses, API keys, Authorization
  headers, and secrets remain out of persistence?
- What user roles are needed without creating a complex permission system?

## Industrial Integration Boundary

- Is any Phase 3 work allowed to approach external plant systems, or should all
  OPC-UA/MQTT, MES/ERP/CMMS, CNC/PLC/SCADA integrations remain out of scope?
- What explicit approvals would be required before any production-impacting
  system integration?
- How will the project preserve the rule that LLM/Agent output never
  participates in deterministic anomaly detection or final safety review?

## Persistent Boundary

No real CNC/PLC/SCADA integration.
No automatic shutdown.
No automatic machining-parameter changes.
No OPC-UA/MQTT.
No MES/ERP/CMMS.
No complex work orders or permissions.
No LangGraph.
Default tests must not call a real provider.
