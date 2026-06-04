# Phase 2.7 Provider Audit Query And Failure Analysis

Date: 2026-06-02

## Scope

Phase 2.7 improves provider audit visibility and failure analysis. It does not
add production provider integration, new external-system connectivity, or any
equipment-control behavior.

## API

The event-scoped provider audit endpoint supports optional filters:

```text
GET /api/events/{event_id}/provider-runs?status=...
GET /api/events/{event_id}/provider-runs?error_code=...
GET /api/events/{event_id}/provider-runs?provider_name=...
GET /api/events/{event_id}/provider-runs?limit=...
```

`limit` is clamped to `1..100` and returns the most recent matching audit rows.

Phase 2.7 also adds sanitized Markdown export:

```text
GET /api/events/{event_id}/provider-runs/markdown
GET /api/events/{event_id}/provider-runs/markdown?error_code=provider_error
```

The export uses the same filters as the JSON endpoint and returns a Markdown
attachment.

## Frontend

The Candidate tab now includes provider audit filters:

```text
status
error_code
provider_name
limit
```

Audit rows show a short failure classification such as:

```text
Provider succeeded
Live mode disabled
Provider error fallback
Missing secret
Missing base URL
Missing model
Manual smoke disabled
Provider timeout
Invalid provider response
Provider unavailable
Provider not found
```

The tab also exposes a sanitized audit Markdown download link for the selected
event and current filters.

## Sanitization

Provider audit JSON and Markdown export include only metadata and fingerprints.
They must not include:

```text
raw prompts
raw provider responses
API keys
Authorization headers
secrets
```

Provider output remains draft candidate review-support material only.
