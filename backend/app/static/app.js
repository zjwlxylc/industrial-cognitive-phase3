const state = {
  snapshot: null,
  events: [],
  timeseries: null,
  selectedEventId: null,
  selectedEvent: null,
  report: null,
  evidence: [],
  agentFindings: [],
  candidateReports: [],
  providerStatus: null,
  providerRuns: [],
  providerRunFilters: {
    status: "",
    error_code: "",
    provider_name: "",
    limit: "",
  },
  feedback: [],
  reviewState: null,
  cases: [],
  similarCases: [],
  timeline: [],
  statusFilter: "all",
  chart: null,
};

const sensorLabels = {
  vibration_rms: "Vibration RMS",
  temperature: "Temperature",
  current: "Current",
  spindle_load: "Spindle load",
};

const sensorColors = {
  vibration_rms: "#176f8f",
  temperature: "#b5572b",
  current: "#5d6fb4",
  spindle_load: "#3c7d4c",
};

const reviewActions = [
  {
    action: "mark_viewed",
    target_status: "viewed",
    label: "Mark viewed",
    icon: "eye",
    summary: "Engineer viewed the report and evidence.",
    from_statuses: ["unreviewed"],
  },
  {
    action: "request_more_evidence",
    target_status: "needs_more_evidence",
    label: "Need evidence",
    icon: "search",
    summary: "Engineer requested more evidence.",
    from_statuses: ["viewed"],
  },
  {
    action: "confirm_assessment",
    target_status: "confirmed",
    label: "Confirm",
    icon: "check-circle",
    summary: "Engineer confirmed the AI assessment.",
    from_statuses: ["viewed", "needs_more_evidence"],
  },
  {
    action: "reject_assessment",
    target_status: "rejected",
    label: "Reject",
    icon: "x-circle",
    summary: "Engineer rejected the AI assessment.",
    from_statuses: ["viewed", "needs_more_evidence"],
  },
  {
    action: "archive_event",
    target_status: "archived",
    label: "Archive",
    icon: "archive",
    summary: "Engineer archived the event.",
    from_statuses: ["confirmed", "rejected"],
  },
  {
    action: "reopen_review",
    target_status: "viewed",
    label: "Reopen",
    icon: "rotate-ccw",
    summary: "Engineer reopened the review.",
    from_statuses: ["confirmed", "rejected", "archived"],
  },
];

async function loadInitialData() {
  const [snapshot, events, timeseries, cases, providerStatus] = await Promise.all([
    fetchJson("/api/snapshot"),
    fetchJson("/api/events"),
    fetchJson("/api/timeseries"),
    fetchJson("/api/cases"),
    fetchJson("/api/provider/status"),
  ]);
  state.snapshot = snapshot;
  state.events = events;
  state.timeseries = timeseries;
  state.cases = cases;
  state.providerStatus = providerStatus;
  if (!state.selectedEventId && events.length) {
    state.selectedEventId = events[0].event_id;
  }
  await loadSelectedEvent();
}

async function loadSelectedEvent() {
  if (!state.selectedEventId) {
    render();
    return;
  }
  const eventId = encodeURIComponent(state.selectedEventId);
  const [event, report, evidence, agentFindings, candidateReports, providerRuns, feedback, reviewState, similarCases, timeline] = await Promise.all([
    fetchJson(`/api/events/${eventId}`),
    fetchJson(`/api/events/${eventId}/report`),
    fetchJson(`/api/events/${eventId}/evidence`),
    fetchJson(`/api/events/${eventId}/agent-findings`),
    fetchJson(`/api/events/${eventId}/candidate-reports`),
    fetchJson(`/api/events/${eventId}/provider-runs${providerRunQueryString()}`),
    fetchJson(`/api/feedback?event_id=${eventId}`),
    fetchJson(`/api/review-state/${eventId}`),
    fetchJson(`/api/events/${eventId}/similar-cases`),
    fetchJson(`/api/events/${eventId}/timeline`),
  ]);
  state.selectedEvent = { ...event, review_status: reviewState.current_status };
  state.report = report;
  state.evidence = evidence;
  state.agentFindings = agentFindings;
  state.candidateReports = candidateReports;
  state.providerRuns = providerRuns;
  state.feedback = feedback;
  state.reviewState = reviewState;
  state.similarCases = similarCases;
  state.timeline = timeline;
  render();
}

async function fetchJson(url) {
  const response = await fetch(url);
  if (!response.ok) {
    throw new Error(`${url} -> ${response.status}`);
  }
  return response.json();
}

async function postJson(url, payload) {
  const response = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const body = await response.json();
  if (!response.ok) {
    throw new Error(body.detail || `${url} -> ${response.status}`);
  }
  return body;
}

async function patchJson(url, payload) {
  const response = await fetch(url, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const body = await response.json();
  if (!response.ok) {
    throw new Error(body.detail || `${url} -> ${response.status}`);
  }
  return body;
}

function render() {
  if (!state.snapshot) {
    return;
  }
  const filteredEvents = filteredEventList();
  document.getElementById("runMeta").textContent =
    `Standalone MVP | fixture ${state.snapshot.fixture_id} | events ${state.events.length} | LLM ${state.snapshot.llm_trace.calls_succeeded ?? 0}/${state.snapshot.llm_trace.calls_attempted ?? 0}`;
  document.getElementById("eventCount").textContent = filteredEvents.length;
  renderEvents(filteredEvents);
  renderChart();
  renderFeatures();
  renderReviewActions();
  renderReport();
  renderEvidence();
  renderAgents();
  renderCandidateReports();
  renderFeedbackHistory();
  renderCases();
  renderTimeline();
  syncIcons();
}

function filteredEventList() {
  if (state.statusFilter === "all") {
    return state.events;
  }
  return state.events.filter((event) => event.review_status === state.statusFilter);
}

function renderEvents(events) {
  const list = document.getElementById("eventList");
  if (!events.length) {
    list.innerHTML = "<p class='muted empty-state'>No events match this review status.</p>";
    return;
  }
  list.innerHTML = events.map((event) => {
    const active = event.event_id === state.selectedEventId ? " active" : "";
    return `
      <button class="event-item${active}" data-event-id="${escapeHtml(event.event_id)}">
        <div class="event-id">${escapeHtml(event.event_id)}</div>
        <div class="event-type">${escapeHtml(event.event_type)}</div>
        <div class="event-meta">
          <span class="badge ${escapeHtml(event.state)}">${escapeHtml(event.state)}</span>
          <span class="badge ${escapeHtml(event.review_status)}">${escapeHtml(statusLabel(event.review_status))}</span>
        </div>
        <div class="event-meta">
          <span>${formatTime(event.time_range.start)} - ${formatTime(event.time_range.end)}</span>
          <span>${Math.round(event.confidence * 100)}%</span>
        </div>
      </button>
    `;
  }).join("");
  list.querySelectorAll(".event-item").forEach((button) => {
    button.addEventListener("click", async () => {
      state.selectedEventId = button.dataset.eventId;
      await loadSelectedEvent();
    });
  });
}

function renderChart() {
  if (!state.chart) {
    state.chart = echarts.init(document.getElementById("timeseriesChart"));
    window.addEventListener("resize", () => state.chart.resize());
  }
  const event = state.selectedEvent;
  if (!event) {
    state.chart.clear();
    return;
  }
  const rows = state.timeseries.rows;
  const selectedSensors = Array.from(document.querySelectorAll(".metric-toggles input:checked")).map((input) => input.value);
  const series = selectedSensors.map((sensor) => ({
    name: `${sensorLabels[sensor]} (${state.timeseries.sensor_units[sensor] || ""})`,
    type: "line",
    smooth: true,
    symbol: "circle",
    symbolSize: 5,
    lineStyle: { width: 2 },
    itemStyle: { color: sensorColors[sensor] },
    data: rows.map((row) => [row.timestamp, row[sensor]]),
  }));
  const windows = state.events.map((item) => [
    {
      name: item.event_id === event.event_id ? "Selected anomaly window" : "Anomaly window",
      xAxis: item.time_range.start,
      itemStyle: { color: item.event_id === event.event_id ? "rgba(166,59,40,0.18)" : "rgba(23,111,143,0.08)" },
    },
    { xAxis: item.time_range.end },
  ]);
  if (series.length) {
    series[0].markArea = { silent: true, data: windows };
  }
  state.chart.setOption({
    animation: false,
    color: selectedSensors.map((sensor) => sensorColors[sensor]),
    tooltip: { trigger: "axis" },
    legend: { top: 8, type: "scroll" },
    grid: { left: 54, right: 24, top: 58, bottom: 54 },
    dataZoom: [{ type: "inside" }, { type: "slider", height: 22, bottom: 16 }],
    xAxis: { type: "time" },
    yAxis: { type: "value", scale: true },
    series,
  }, true);
  document.getElementById("selectedEventTitle").textContent = event.event_type;
  document.getElementById("selectedEventWindow").textContent =
    `${event.event_id} | ${formatDateTime(event.time_range.start)} - ${formatDateTime(event.time_range.end)}`;
}

function focusCurrentWindow() {
  const event = state.selectedEvent;
  if (!event || !state.chart) {
    return;
  }
  const start = new Date(event.time_range.start).getTime() - 10 * 60 * 1000;
  const end = new Date(event.time_range.end).getTime() + 10 * 60 * 1000;
  state.chart.dispatchAction({
    type: "dataZoom",
    startValue: new Date(start).toISOString(),
    endValue: new Date(end).toISOString(),
  });
}

function showAllTimeseries() {
  if (state.chart) {
    state.chart.dispatchAction({ type: "dataZoom", start: 0, end: 100 });
  }
}

function renderFeatures() {
  const strip = document.getElementById("featureStrip");
  if (!state.selectedEvent) {
    strip.innerHTML = "";
    return;
  }
  strip.innerHTML = state.selectedEvent.features.map((feature) => `
    <div class="feature">
      <strong>${escapeHtml(feature.name)}: ${escapeHtml(String(feature.value))} ${escapeHtml(feature.unit)}</strong>
      <span>${escapeHtml(feature.description)}</span>
    </div>
  `).join("");
}

function renderReviewActions() {
  const target = document.getElementById("reviewActions");
  if (!state.reviewState) {
    target.innerHTML = "";
    return;
  }
  const current = state.reviewState.current_status;
  target.innerHTML = `
    <div class="review-state-line">
      <span class="badge ${escapeHtml(current)}">${escapeHtml(statusLabel(current))}</span>
      <span>Updated ${escapeHtml(formatDateTime(state.reviewState.updated_at))}</span>
    </div>
    <div class="review-action-buttons">
      ${reviewActions.map((item) => {
        const enabled = item.from_statuses.includes(current);
        return `
          <button class="mini-button review-action" type="button"
            data-action="${escapeHtml(item.action)}"
            data-target-status="${escapeHtml(item.target_status)}"
            data-summary="${escapeHtml(item.summary)}"
            title="${enabled ? "" : "Action is not legal from the current state"}"
            ${enabled ? "" : "disabled"}>
            <i data-lucide="${escapeHtml(item.icon)}"></i><span>${escapeHtml(item.label)}</span>
          </button>
        `;
      }).join("")}
      <button class="mini-button" id="createCaseDraftButton" type="button"><i data-lucide="book-plus"></i><span>Create case draft</span></button>
    </div>
    <p id="reviewActionStatus" class="status-line"></p>
  `;
  target.querySelectorAll(".review-action").forEach((button) => {
    button.addEventListener("click", () => submitReviewAction(button));
  });
  document.getElementById("createCaseDraftButton").addEventListener("click", createCaseDraft);
}

async function submitReviewAction(button) {
  const statusLine = document.getElementById("reviewActionStatus");
  statusLine.textContent = "Saving review action...";
  try {
    await postJson(`/api/events/${encodeURIComponent(state.selectedEventId)}/review-actions`, {
      action: button.dataset.action,
      target_status: button.dataset.targetStatus,
      summary: button.dataset.summary,
    });
    statusLine.textContent = "Review state saved.";
    await loadInitialData();
  } catch (error) {
    statusLine.textContent = `Save failed: ${error.message}`;
  }
}

async function createCaseDraft() {
  const statusLine = document.getElementById("reviewActionStatus");
  statusLine.textContent = "Creating case draft...";
  try {
    const created = await postJson(`/api/events/${encodeURIComponent(state.selectedEventId)}/case-draft`, {});
    statusLine.textContent = `Created ${created.case_id}`;
    await loadInitialData();
    activateTab("cases");
  } catch (error) {
    statusLine.textContent = `Case draft failed: ${error.message}`;
  }
}

async function generateCandidateReport() {
  const statusLine = document.getElementById("candidateReportStatus");
  statusLine.textContent = "Generating candidate report...";
  try {
    const created = await postJson(`/api/events/${encodeURIComponent(state.selectedEventId)}/candidate-report`, {});
    statusLine.textContent = `Generated ${created.candidate_report_id}`;
    await loadSelectedEvent();
    activateTab("candidate");
  } catch (error) {
    statusLine.textContent = `Candidate generation failed: ${error.message}`;
  }
}

async function runManualProviderSmoke() {
  const statusLine = document.getElementById("candidateReportStatus");
  const confirmed = window.confirm(
    "Manual provider smoke creates one draft candidate report only. It does not control equipment and does not store raw prompts, raw responses, API keys, or Authorization headers. Continue?"
  );
  if (!confirmed) {
    statusLine.textContent = "Manual provider smoke cancelled.";
    return;
  }
  statusLine.textContent = "Running manual provider smoke...";
  try {
    const created = await postJson(`/api/events/${encodeURIComponent(state.selectedEventId)}/provider-smoke-test`, {});
    statusLine.textContent = `Manual smoke generated ${created.candidate_report_id}`;
    await loadInitialData();
    activateTab("candidate");
  } catch (error) {
    statusLine.textContent = `Manual smoke failed: ${error.message}`;
    await loadSelectedEvent();
    activateTab("candidate");
  }
}

async function applyProviderRunFilters() {
  const eventId = encodeURIComponent(state.selectedEventId);
  state.providerRuns = await fetchJson(`/api/events/${eventId}/provider-runs${providerRunQueryString()}`);
  render();
  activateTab("candidate");
}

async function updateCandidateReportStatus(candidateReportId, candidateStatus, reviewForm = null) {
  const statusLine = document.getElementById("candidateReportStatus");
  statusLine.textContent = `Marking candidate ${candidateStatus}...`;
  const payload = { candidate_status: candidateStatus };
  if (reviewForm) {
    const form = new FormData(reviewForm);
    payload.quality_usefulness = form.get("quality_usefulness");
    payload.evidence_alignment = form.get("evidence_alignment");
    payload.missing_or_wrong_points = form.get("missing_or_wrong_points");
    payload.engineer_notes = form.get("engineer_notes");
  }
  try {
    await patchJson(`/api/candidate-reports/${encodeURIComponent(candidateReportId)}`, payload);
    statusLine.textContent = `Candidate marked ${candidateStatus}.`;
    await loadSelectedEvent();
    activateTab("candidate");
  } catch (error) {
    statusLine.textContent = `Candidate update failed: ${error.message}`;
  }
}

async function submitCaseUpdate(formElement) {
  const statusLine = formElement.querySelector(".case-edit-status");
  const form = new FormData(formElement);
  const payload = {
    title: form.get("title"),
    confirmed_cause: form.get("confirmed_cause"),
    final_action: form.get("final_action"),
    applicability_notes: form.get("applicability_notes"),
    case_status: form.get("case_status"),
  };
  statusLine.textContent = "Saving case...";
  try {
    const caseId = formElement.dataset.caseId;
    await patchJson(`/api/cases/${encodeURIComponent(caseId)}`, payload);
    statusLine.textContent = "Case saved.";
    await loadInitialData();
    activateTab("cases");
  } catch (error) {
    statusLine.textContent = `Case save failed: ${error.message}`;
  }
}

function renderReport() {
  const report = state.report;
  const event = state.selectedEvent;
  const target = document.getElementById("reportTab");
  if (!report || !event) {
    target.innerHTML = "<p class='muted'>No report available.</p>";
    return;
  }
  target.innerHTML = `
    <div class="summary-box">
      <h3>Report summary</h3>
      <p>${escapeHtml(report.executive_summary)}</p>
      <div class="kv">
        <span>Risk</span><strong>${escapeHtml(report.risk_level)}</strong>
        <span>Human check</span><strong>${report.requires_human_confirmation ? "Required" : "Not required"}</strong>
        <span>Report ID</span><code>${escapeHtml(report.report_id)}</code>
      </div>
      <div class="download-row">
        <a class="download-link" href="/api/events/${encodeURIComponent(event.event_id)}/report-file/md" download>Download Markdown</a>
        <a class="download-link" href="/api/events/${encodeURIComponent(event.event_id)}/report-file/json" download>Download JSON</a>
      </div>
    </div>
    <h3>Key observations</h3>
    <ul class="list-block">${report.key_observations.map((item) => `<li>${escapeHtml(item)}</li>`).join("")}</ul>
    <h3>Possible causes</h3>
    ${report.possible_causes.map((cause) => `
      <div class="action-item">
        <strong>${escapeHtml(cause.cause)}</strong>
        <p class="muted">Confidence ${Math.round(cause.confidence * 100)}% | ${escapeHtml(cause.status)}</p>
      </div>
    `).join("")}
    <h3>Recommended actions</h3>
    ${report.recommended_actions.map((action) => `
      <div class="action-item">
        <strong>${escapeHtml(action.action)}</strong>
        <p class="muted">${escapeHtml(action.action_type)} | ${action.requires_human_confirmation ? "Needs human confirmation" : "Field inspection item"}</p>
      </div>
    `).join("")}
    <h3>Safety review</h3>
    <ul class="list-block">
      ${(report.blocked_actions || []).map((item) => `<li>${escapeHtml(item)}</li>`).join("") || "<li>No automatic control action.</li>"}
    </ul>
  `;
}

function renderEvidence() {
  const target = document.getElementById("evidenceTab");
  target.innerHTML = state.evidence.map((item) => `
    <article class="evidence-item" id="evidence-${safeDomId(item.evidence_id)}">
      <code>${escapeHtml(item.evidence_id)}</code>
      <h3>${escapeHtml(item.title)}</h3>
      <p>${escapeHtml(item.content_summary)}</p>
      <p class="muted">${escapeHtml(item.source_type)} | relevance ${Math.round(item.relevance_score * 100)}%</p>
      <p class="muted">${escapeHtml(item.source_path)}</p>
    </article>
  `).join("");
}

function renderAgents() {
  const target = document.getElementById("agentsTab");
  target.innerHTML = state.agentFindings.map((finding) => `
    <article class="agent-item">
      <code>${escapeHtml(finding.agent_name)} / ${escapeHtml(finding.finding_type)}</code>
      <h3>${Math.round(finding.confidence * 100)}% confidence</h3>
      <p>${escapeHtml(finding.summary)}</p>
      <p class="muted">Evidence: ${renderEvidenceLinks(finding.evidence_ids)}</p>
      ${finding.recommended_next_steps.length ? `<ul class="list-block">${finding.recommended_next_steps.map((item) => `<li>${escapeHtml(item)}</li>`).join("")}</ul>` : ""}
    </article>
  `).join("");
  target.querySelectorAll(".evidence-link").forEach((button) => {
    button.addEventListener("click", () => jumpToEvidence(button.dataset.evidenceId));
  });
}

function renderCandidateReports() {
  const target = document.getElementById("candidateTab");
  const reports = state.candidateReports || [];
  const providerStatus = renderProviderStatus();
  const providerRuns = renderProviderRuns();
  const reportMarkup = reports.length ? reports.map((item) => `
    <article class="candidate-item">
      <div class="candidate-head">
        <h3>${escapeHtml(item.title)}</h3>
        <span class="badge ${escapeHtml(item.candidate_status)}">${escapeHtml(item.candidate_status)}</span>
      </div>
      <p class="muted">${escapeHtml(item.generator_name)} | ${escapeHtml(formatDateTime(item.created_at))}</p>
      ${renderCandidateProviderMetadata(item)}
      <div class="download-row">
        <a class="download-link" href="/api/candidate-reports/${encodeURIComponent(item.candidate_report_id)}/markdown" download>Download Markdown</a>
      </div>
      ${renderCandidateExportRecords(item.export_records || [])}
      ${item.candidate_status === "draft" ? candidateQualityReview(item) : renderCandidateReviewSummary(item)}
      <p>${escapeHtml(item.summary)}</p>
      <h3>Evidence refs</h3>
      <p class="muted">${renderEvidenceLinks(item.evidence_refs)}</p>
      <h3>Missing information</h3>
      <ul class="list-block">${item.missing_information.map((text) => `<li>${escapeHtml(text)}</li>`).join("") || "<li>No missing information listed.</li>"}</ul>
      <h3>Safety notes</h3>
      <ul class="list-block">${item.safety_notes.map((text) => `<li>${escapeHtml(text)}</li>`).join("")}</ul>
    </article>
  `).join("") : "<p class='muted'>No candidate reports for the selected event.</p>";
  target.innerHTML = `
    ${providerStatus}
    <div class="candidate-toolbar">
      <button class="primary-button" id="generateCandidateReportButton" type="button"><i data-lucide="file-plus-2"></i><span>Generate candidate</span></button>
      <button class="mini-button" id="manualSmokeButton" type="button" ${state.providerStatus?.network_call_allowed ? "" : "disabled"} title="${state.providerStatus?.network_call_allowed ? "Run one explicit manual provider smoke" : "Manual smoke is disabled until all readiness gates pass"}"><i data-lucide="flask-conical"></i><span>Manual smoke</span></button>
      <p id="candidateReportStatus" class="status-line"></p>
    </div>
    ${providerRuns}
    ${reportMarkup}
  `;
  document.getElementById("generateCandidateReportButton").addEventListener("click", generateCandidateReport);
  document.getElementById("manualSmokeButton").addEventListener("click", runManualProviderSmoke);
  bindProviderRunFilterControls(target);
  target.querySelectorAll(".candidate-status-action").forEach((button) => {
    button.addEventListener("click", () => updateCandidateReportStatus(
      button.dataset.candidateReportId,
      button.dataset.candidateStatus,
      button.closest(".candidate-quality-review"),
    ));
  });
  target.querySelectorAll(".evidence-link").forEach((button) => {
    button.addEventListener("click", () => jumpToEvidence(button.dataset.evidenceId));
  });
}

function candidateQualityReview(item) {
  return `
    <form class="candidate-quality-review" data-candidate-report-id="${escapeHtml(item.candidate_report_id)}">
      <label>Usefulness
        <select name="quality_usefulness">
          ${candidateReviewOption("", "Not recorded", item.quality_usefulness)}
          ${candidateReviewOption("useful", "Useful", item.quality_usefulness)}
          ${candidateReviewOption("partially_useful", "Partially useful", item.quality_usefulness)}
          ${candidateReviewOption("not_useful", "Not useful", item.quality_usefulness)}
        </select>
      </label>
      <label>Evidence alignment
        <select name="evidence_alignment">
          ${candidateReviewOption("", "Not recorded", item.evidence_alignment)}
          ${candidateReviewOption("aligned", "Aligned", item.evidence_alignment)}
          ${candidateReviewOption("partially_aligned", "Partially aligned", item.evidence_alignment)}
          ${candidateReviewOption("misaligned", "Misaligned", item.evidence_alignment)}
        </select>
      </label>
      <label>Missing or wrong points
        <textarea name="missing_or_wrong_points" rows="2">${escapeHtml(item.missing_or_wrong_points || "")}</textarea>
      </label>
      <label>Engineer notes
        <textarea name="engineer_notes" rows="2">${escapeHtml(item.engineer_notes || "")}</textarea>
      </label>
      <div class="candidate-actions">
        <button class="mini-button candidate-status-action" type="button"
          data-candidate-report-id="${escapeHtml(item.candidate_report_id)}"
          data-candidate-status="reviewed"><i data-lucide="check-circle"></i><span>Mark reviewed</span></button>
        <button class="mini-button candidate-status-action" type="button"
          data-candidate-report-id="${escapeHtml(item.candidate_report_id)}"
          data-candidate-status="rejected"><i data-lucide="x-circle"></i><span>Reject draft</span></button>
      </div>
    </form>
  `;
}

function candidateReviewOption(value, label, selectedValue) {
  return `<option value="${escapeHtml(value)}" ${value === (selectedValue || "") ? "selected" : ""}>${escapeHtml(label)}</option>`;
}

function renderCandidateReviewSummary(item) {
  if (!item.quality_usefulness && !item.evidence_alignment && !item.missing_or_wrong_points && !item.engineer_notes) {
    return "<p class='muted'>No candidate quality review details recorded.</p>";
  }
  return `
    <div class="candidate-review-summary">
      <p class="muted">Quality ${escapeHtml(item.quality_usefulness || "not recorded")} | Evidence ${escapeHtml(item.evidence_alignment || "not recorded")} | Reviewed ${escapeHtml(item.reviewed_at ? formatDateTime(item.reviewed_at) : "not recorded")}</p>
      ${item.missing_or_wrong_points ? `<p>${escapeHtml(item.missing_or_wrong_points)}</p>` : ""}
      ${item.engineer_notes ? `<p class="muted">Engineer notes: ${escapeHtml(item.engineer_notes)}</p>` : ""}
    </div>
  `;
}

function renderCandidateExportRecords(records) {
  if (!records.length) {
    return "<p class='muted'>No candidate exports recorded.</p>";
  }
  return `
    <div class="candidate-export-records">
      ${records.map((record) => `
        <p class="muted">Export ${escapeHtml(record.export_format)} | ${escapeHtml(record.export_scope)} | sanitized ${record.sanitized ? "yes" : "no"} | ${escapeHtml(formatDateTime(record.exported_at))}</p>
      `).join("")}
    </div>
  `;
}

function renderProviderStatus() {
  const status = state.providerStatus;
  if (!status) return "";
  const readinessItems = [
    ["Adapter", status.adapter_available],
    ["Live mode", status.live_mode_enabled],
    ["Secret", status.secret_present],
    ["Base URL", status.base_url_present],
    ["Model", status.model_present],
    ["Manual flag", status.manual_smoke_flag_enabled],
    ["Network allowed", status.network_call_allowed],
  ];
  const blockers = status.readiness_blockers || [];
  return `
    <div class="summary-box">
      <h3>Provider readiness</h3>
      <div class="kv">
        <span>Configured</span><strong>${escapeHtml(status.configured_provider)}</strong>
        <span>Live gate</span><strong>${status.live_provider_enabled ? "Enabled" : "Disabled"}</strong>
        <span>Fallback</span><strong>${escapeHtml(status.fallback_provider || "None")}</strong>
        <span>Real adapters</span><strong>${status.real_provider_adapters_available ? "Available" : "Unavailable"}</strong>
        <span>Network calls</span><strong>${status.network_model_calls_enabled ? "Enabled" : "Disabled"}</strong>
      </div>
      <div class="readiness-grid">
        ${readinessItems.map(([label, enabled]) => `
          <span class="readiness-pill ${enabled ? "ready" : "blocked"}">
            ${escapeHtml(label)}: ${enabled ? "yes" : "no"}
          </span>
        `).join("")}
      </div>
      <p class="muted">Readiness blockers: ${blockers.length ? escapeHtml(blockers.join(", ")) : "none"}</p>
      <p class="muted">Manual smoke is an explicit one-event operator action. It only creates draft review-support material.</p>
      <p class="muted">Manual smoke limit: one attempt per event in the current runtime database.</p>
    </div>
  `;
}

function renderProviderRuns() {
  const runs = state.providerRuns || [];
  return `
    ${renderProviderRunFilters()}
    <h3>Provider audit</h3>
    <div class="download-row">
      <a class="download-link" href="${escapeHtml(providerRunsExportHref())}" download>Download audit Markdown</a>
    </div>
    ${runs.length ? runs.map((run) => `
      <div class="action-item">
        <strong>${escapeHtml(run.provider_name)} / ${escapeHtml(run.status)}</strong>
        <span class="provider-failure-pill">${escapeHtml(providerFailureLabel(run))}</span>
        <p class="muted">Mode ${escapeHtml(run.provider_mode)} | Source ${escapeHtml(run.trigger_source || "candidate_report")} | fallback ${run.fallback_used ? "yes" : "no"} | duration ${escapeHtml(String(run.duration_ms))} ms</p>
        ${run.fallback_reason ? `<p>${escapeHtml(run.fallback_reason)}</p>` : ""}
        <p class="muted">Request ${escapeHtml(shortFingerprint(run.request_fingerprint))}${run.response_fingerprint ? ` | Response ${escapeHtml(shortFingerprint(run.response_fingerprint))}` : ""}</p>
      </div>
    `).join("") : "<p class='muted'>No provider audit runs match the selected filters.</p>"}
  `;
}

function renderProviderRunFilters() {
  const filters = state.providerRunFilters;
  return `
    <div class="provider-run-filters">
      <label>Status
        <select data-provider-run-filter="status">
          ${providerFilterOption("", "All", filters.status)}
          ${providerFilterOption("succeeded", "Succeeded", filters.status)}
          ${providerFilterOption("failed_fallback", "Failed fallback", filters.status)}
          ${providerFilterOption("disabled_fallback", "Disabled fallback", filters.status)}
          ${providerFilterOption("failed", "Failed", filters.status)}
        </select>
      </label>
      <label>Error code
        <select data-provider-run-filter="error_code">
          ${providerFilterOption("", "All", filters.error_code)}
          ${providerFilterOption("live_disabled", "Live disabled", filters.error_code)}
          ${providerFilterOption("provider_error", "Provider error", filters.error_code)}
          ${providerFilterOption("missing_secret", "Missing secret", filters.error_code)}
          ${providerFilterOption("missing_base_url", "Missing base URL", filters.error_code)}
          ${providerFilterOption("missing_model", "Missing model", filters.error_code)}
          ${providerFilterOption("manual_live_smoke_disabled", "Manual smoke disabled", filters.error_code)}
          ${providerFilterOption("provider_timeout", "Timeout", filters.error_code)}
          ${providerFilterOption("provider_invalid_response", "Invalid response", filters.error_code)}
          ${providerFilterOption("provider_unavailable", "Unavailable", filters.error_code)}
        </select>
      </label>
      <label>Provider
        <select data-provider-run-filter="provider_name">
          ${providerFilterOption("", "All", filters.provider_name)}
          ${providerFilterOption("fake_success_v1", "fake_success_v1", filters.provider_name)}
          ${providerFilterOption("fake_failure_v1", "fake_failure_v1", filters.provider_name)}
          ${providerFilterOption("real_provider_v1", "real_provider_v1", filters.provider_name)}
        </select>
      </label>
      <label>Recent
        <select data-provider-run-filter="limit">
          ${providerFilterOption("", "All", filters.limit)}
          ${providerFilterOption("1", "1", filters.limit)}
          ${providerFilterOption("3", "3", filters.limit)}
          ${providerFilterOption("5", "5", filters.limit)}
          ${providerFilterOption("10", "10", filters.limit)}
        </select>
      </label>
    </div>
  `;
}

function bindProviderRunFilterControls(container) {
  container.querySelectorAll("[data-provider-run-filter]").forEach((control) => {
    control.addEventListener("change", async () => {
      state.providerRunFilters[control.dataset.providerRunFilter] = control.value;
      await applyProviderRunFilters();
    });
  });
}

function providerFilterOption(value, label, selectedValue) {
  return `<option value="${escapeHtml(value)}" ${value === selectedValue ? "selected" : ""}>${escapeHtml(label)}</option>`;
}

function providerRunQueryString() {
  const params = new URLSearchParams();
  Object.entries(state.providerRunFilters).forEach(([key, value]) => {
    if (value) params.set(key, value);
  });
  const query = params.toString();
  return query ? `?${query}` : "";
}

function providerRunsExportHref() {
  const eventId = encodeURIComponent(state.selectedEventId);
  return `/api/events/${eventId}/provider-runs/markdown${providerRunQueryString()}`;
}

function providerFailureLabel(run) {
  if (run.status === "succeeded") return "Provider succeeded";
  if (run.status === "disabled_fallback") return "Live mode disabled";
  const labels = {
    live_disabled: "Live mode disabled",
    provider_error: "Provider error fallback",
    missing_secret: "Missing secret",
    missing_base_url: "Missing base URL",
    missing_model: "Missing model",
    manual_live_smoke_disabled: "Manual smoke disabled",
    provider_timeout: "Provider timeout",
    provider_invalid_response: "Invalid provider response",
    provider_unavailable: "Provider unavailable",
    provider_not_found: "Provider not found",
  };
  return labels[run.error_code] || run.error_code || run.status;
}

function renderCandidateProviderMetadata(item) {
  const rows = [];
  if (item.provider_mode) rows.push(`Provider mode: ${escapeHtml(item.provider_mode)}`);
  if (item.provider_status) rows.push(`Provider status: ${escapeHtml(item.provider_status)}`);
  if (typeof item.fallback_used === "boolean") rows.push(`Fallback used: ${item.fallback_used ? "yes" : "no"}`);
  if (!rows.length) return "";
  return `<p class="muted">${rows.join(" | ")}</p>`;
}

function shortFingerprint(value) {
  if (!value) return "none";
  return value.length > 12 ? value.slice(0, 12) : value;
}

function renderEvidenceLinks(evidenceIds) {
  if (!evidenceIds.length) {
    return "None";
  }
  return evidenceIds.map((id) => `<button class="evidence-link" type="button" data-evidence-id="${escapeHtml(id)}">${escapeHtml(id)}</button>`).join(", ");
}

function jumpToEvidence(evidenceId) {
  activateTab("evidence");
  const card = document.getElementById(`evidence-${safeDomId(evidenceId)}`);
  if (!card) {
    return;
  }
  document.querySelectorAll(".evidence-item").forEach((item) => item.classList.remove("highlight"));
  card.classList.add("highlight");
  card.scrollIntoView({ behavior: "smooth", block: "start" });
}

function renderFeedbackHistory() {
  const target = document.getElementById("feedbackHistory");
  if (!state.feedback.length) {
    target.innerHTML = "<p class='muted'>No feedback for the selected event.</p>";
    return;
  }
  target.innerHTML = state.feedback.map((item) => `
    <article class="feedback-record">
      <strong>${escapeHtml(statusLabel(item.review_status))} | ${escapeHtml(item.feedback_id)}</strong>
      <p class="muted">${escapeHtml(item.created_at || "")}</p>
      <p>${escapeHtml(item.actual_cause || "No actual cause recorded.")}</p>
      <p class="muted">Final action: ${escapeHtml(item.final_action || "Not recorded.")} | Human confirmation: ${item.human_confirmation ? "yes" : "no"}</p>
      ${item.engineer_notes ? `<p class="muted">Notes: ${escapeHtml(item.engineer_notes)}</p>` : ""}
    </article>
  `).join("");
}

function renderCases() {
  const target = document.getElementById("casesTab");
  const similarMarkup = state.similarCases.length ? state.similarCases.map((item) => `
    <article class="case-entry similar-case">
      <div class="score-pill">${escapeHtml(item.score)}</div>
      <div>
        <h3>${escapeHtml(item.title)}</h3>
        <p class="muted">Source ${escapeHtml(item.source_event_id)} | ${escapeHtml(item.case_status)} | ${escapeHtml(item.anomaly_type)}</p>
        <p class="muted">Reasons: ${escapeHtml(item.match_reasons.join(", "))}</p>
        <p>Confirmed cause: ${escapeHtml(item.confirmed_cause || "Not recorded.")}</p>
        <p class="muted">Final action: ${escapeHtml(item.final_action || "Not recorded.")}</p>
      </div>
    </article>
  `).join("") : "<p class='muted'>No similar cases for the selected event.</p>";
  const caseBaseMarkup = state.cases.length ? state.cases.map((item) => `
    <article class="case-entry">
      <h3>${escapeHtml(item.title)}</h3>
      <div class="kv">
        <span>Case ID</span><code>${escapeHtml(item.case_id)}</code>
        <span>Status</span><strong>${escapeHtml(item.case_status)}</strong>
        <span>Anomaly</span><strong>${escapeHtml(item.anomaly_type)}</strong>
      </div>
      <p>${escapeHtml(item.symptom_summary)}</p>
      <form class="case-edit-form" data-case-id="${escapeHtml(item.case_id)}">
        <label>Title
          <input name="title" value="${escapeHtml(item.title)}">
        </label>
        <label>Case status
          <select name="case_status">
            ${["draft", "active", "archived"].map((status) => `
              <option value="${status}" ${item.case_status === status ? "selected" : ""}>${status}</option>
            `).join("")}
          </select>
        </label>
        <label>Confirmed cause
          <input name="confirmed_cause" value="${escapeHtml(item.confirmed_cause || "")}">
        </label>
        <label>Final action
          <input name="final_action" value="${escapeHtml(item.final_action || "")}">
        </label>
        <label>Applicability notes
          <textarea name="applicability_notes" rows="3">${escapeHtml(item.applicability_notes || "")}</textarea>
        </label>
        <button class="mini-button" type="submit"><i data-lucide="save"></i><span>Save case</span></button>
        <p class="status-line case-edit-status"></p>
      </form>
    </article>
  `).join("") : "<p class='muted'>No case drafts yet.</p>";
  target.innerHTML = `
    <section class="case-section">
      <h3>Similar cases</h3>
      ${similarMarkup}
    </section>
    <section class="case-section">
      <h3>Case base</h3>
      ${caseBaseMarkup}
    </section>
  `;
  target.querySelectorAll(".case-edit-form").forEach((formElement) => {
    formElement.addEventListener("submit", async (event) => {
      event.preventDefault();
      await submitCaseUpdate(formElement);
    });
  });
}

function renderTimeline() {
  const target = document.getElementById("timelineTab");
  if (!state.timeline.length) {
    target.innerHTML = "<p class='muted'>No timeline entries for the selected event.</p>";
    return;
  }
  target.innerHTML = `
    <div class="timeline-list">
      ${state.timeline.map((item) => `
        <article class="timeline-entry">
          <div class="timeline-dot"></div>
          <div>
            <strong>${escapeHtml(timelineLabel(item.event_type))}</strong>
            <p class="muted">${escapeHtml(formatDateTime(item.created_at))}</p>
            <p>${escapeHtml(item.summary)}</p>
            ${item.from_status || item.to_status ? `<p class="muted">${escapeHtml(item.from_status || "-")} -> ${escapeHtml(item.to_status || "-")}</p>` : ""}
          </div>
        </article>
      `).join("")}
    </div>
  `;
}

document.querySelectorAll(".tab").forEach((button) => {
  button.addEventListener("click", () => activateTab(button.dataset.tab));
});

function activateTab(tabName) {
  document.querySelectorAll(".tab").forEach((item) => item.classList.remove("active"));
  document.querySelectorAll(".tab-body").forEach((item) => item.classList.remove("active"));
  document.querySelector(`.tab[data-tab="${tabName}"]`).classList.add("active");
  document.getElementById(`${tabName}Tab`).classList.add("active");
}

document.querySelectorAll(".metric-toggles input").forEach((input) => {
  input.addEventListener("change", renderChart);
});

document.getElementById("statusFilter").addEventListener("change", (event) => {
  state.statusFilter = event.target.value;
  render();
});

document.getElementById("refreshButton").addEventListener("click", loadInitialData);
document.getElementById("focusWindowButton").addEventListener("click", focusCurrentWindow);
document.getElementById("showAllButton").addEventListener("click", showAllTimeseries);

document.getElementById("feedbackForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  const formElement = event.currentTarget;
  const form = new FormData(formElement);
  const rawCorrect = form.get("is_ai_assessment_correct");
  const payload = {
    event_id: state.selectedEvent.event_id,
    report_id: state.report.report_id,
    review_status: form.get("review_status"),
    is_ai_assessment_correct: rawCorrect === "" ? null : rawCorrect === "true",
    actual_cause: form.get("actual_cause"),
    final_action: form.get("final_action"),
    should_add_to_case_base: form.get("should_add_to_case_base") === "on",
    engineer_notes: form.get("engineer_notes"),
    human_confirmation: form.get("human_confirmation") === "on",
  };
  const statusLine = document.getElementById("feedbackStatus");
  statusLine.textContent = "Saving feedback...";
  try {
    const saved = await postJson("/api/feedback", payload);
    statusLine.textContent = `Saved ${saved.feedback_id}`;
    formElement.reset();
    await loadInitialData();
  } catch (error) {
    statusLine.textContent = `Save failed: ${error.message}`;
  }
});

function statusLabel(status) {
  const labels = {
    unreviewed: "Unreviewed",
    viewed: "Viewed",
    needs_more_evidence: "Needs evidence",
    confirmed: "Confirmed",
    rejected: "Rejected",
    archived: "Archived",
  };
  return labels[status] || status || "Unreviewed";
}

function timelineLabel(eventType) {
  const labels = {
    event_imported: "Event imported",
    event_viewed: "Event viewed",
    status_changed: "Status changed",
    candidate_report_generated: "Candidate report generated",
    candidate_report_reviewed: "Candidate report reviewed",
    candidate_report_rejected: "Candidate report rejected",
    feedback_submitted: "Feedback submitted",
    human_confirmed: "Human confirmed",
    review_reopened: "Review reopened",
    archived: "Archived",
  };
  return labels[eventType] || eventType;
}

function formatTime(value) {
  return new Date(value).toLocaleTimeString("zh-CN", { hour: "2-digit", minute: "2-digit", hour12: false });
}

function formatDateTime(value) {
  return new Date(value).toLocaleString("zh-CN", { hour12: false });
}

function escapeHtml(value) {
  return String(value ?? "").replace(/[&<>"']/g, (char) => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#039;",
  }[char]));
}

function safeDomId(value) {
  return String(value ?? "").replace(/[^a-zA-Z0-9_-]/g, "_");
}

function syncIcons() {
  if (window.lucide) {
    window.lucide.createIcons();
  }
}

loadInitialData().catch((error) => {
  document.getElementById("runMeta").textContent = `Load failed: ${error.message}`;
});
