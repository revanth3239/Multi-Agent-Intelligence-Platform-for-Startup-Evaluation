/**
 * startup_profile.js – Loads startup details, populates switcher, wires Run AI Analysis.
 * Requires common.js.
 */

let currentStartupId = null;

// ---------------------------------------------------------------------------
// Bootstrap
// ---------------------------------------------------------------------------

(async function init() {
  const params = new URLSearchParams(window.location.search);
  let id = params.get("id");

  // Load all startups for the switcher dropdown
  const listRes  = await api("/api/startups");
  if (!listRes) return;
  const listData = await listRes.json();
  const allStartups = listData.startups || [];

  populateSwitcher(allStartups, id);

  // Fall back to first startup if no id given
  if (!id && allStartups.length > 0) {
    id = String(allStartups[0].id);
    window.history.replaceState({}, "", `?id=${id}`);
  }

  if (!id) {
    showProfileError("No startups found. Add one from the dashboard.");
    return;
  }

  currentStartupId = id;
  await loadStartupProfile(id);
})();

// ---------------------------------------------------------------------------
// Switcher dropdown
// ---------------------------------------------------------------------------

function populateSwitcher(startups, currentId) {
  const sel = document.getElementById("startup-switcher");
  if (!sel) return;

  sel.innerHTML = startups.map(s =>
    `<option value="${s.id}" ${String(s.id) === String(currentId) ? "selected" : ""}>
      ${escapeHtml(s.name)}
    </option>`
  ).join("");

  sel.addEventListener("change", () => {
    const newId = sel.value;
    window.location.href = `/startup_profile.html?id=${newId}`;
  });
}

// ---------------------------------------------------------------------------
// Load profile
// ---------------------------------------------------------------------------

async function loadStartupProfile(id) {
  const sRes  = await api(`/api/startups/${id}`);
  if (!sRes) return;
  const sData = await sRes.json();

  if (sData.status !== "success") {
    showProfileError(sData.message || "Startup not found");
    return;
  }
  renderStartupDetails(sData.startup);

  const aRes  = await api(`/api/startups/${id}/analysis`);
  if (!aRes) return;
  const aData = await aRes.json();

  if (aData.analysis) {
    renderAnalysis(aData.analysis);
  }
}

// ---------------------------------------------------------------------------
// Render startup details
// ---------------------------------------------------------------------------

function renderStartupDetails(s) {
  document.title = `${s.name} | Investment Intelligence`;

  document.getElementById("company-initial").textContent  = (s.name || "?")[0].toUpperCase();
  document.getElementById("company-name").textContent     = s.name;
  document.getElementById("company-subtitle").textContent =
    [s.industry, s.location].filter(Boolean).join(" · ");

  document.getElementById("info-founded").textContent   = s.founded_year  || "—";
  document.getElementById("info-founder").textContent   = s.founder       || "—";
  document.getElementById("info-industry").textContent  = s.industry      || "—";
  document.getElementById("info-funding").textContent   = formatMoney(s.funding);
  document.getElementById("info-employees").textContent = s.employees != null ? s.employees : "—";
  document.getElementById("info-stage").textContent     = s.stage         || "—";
  document.getElementById("info-revenue").textContent   = formatMoney(s.revenue);
  document.getElementById("info-growth").textContent    =
    s.growth_rate != null ? s.growth_rate + "%" : "—";
  document.getElementById("info-description").textContent = s.description || "—";
  document.getElementById("info-competitors").textContent = s.competitors  || "—";
}

// ---------------------------------------------------------------------------
// Render analysis
// ---------------------------------------------------------------------------

function renderAnalysis(analysis) {
  const overall = analysis.overall_score;

  // Score circle
  document.getElementById("score-value").textContent = overall ?? "—";
  const circle = document.getElementById("score-circle");
  circle.className = "score-circle " + (
    overall >= 80 ? "score-green" : overall >= 60 ? "score-amber" : "score-red"
  );

  // Recommendation
  const rec = analysis.recommendation || "—";
  const recEl = document.getElementById("rec-label");
  recEl.textContent = rec;
  recEl.className   = "recommendation-label " + (
    rec === "Invest" ? "rec-invest" : rec === "Monitor" ? "rec-monitor" : "rec-avoid"
  );

  document.getElementById("rec-summary").textContent = analysis.summary || "";
  document.getElementById("rec-risk").innerHTML = "Risk Level: " + badge(analysis.risk_level);
  document.getElementById("analysis-date").textContent =
    analysis.created_at ? new Date(analysis.created_at).toLocaleDateString() : "";

  // Agent cards — handle both "agent" (POST response) and "agent_name" (GET response)
  const agents = analysis.agent_results || [];
  const KEY_MAP = {
    "Startup Evaluation":  "startup",
    "Market Analysis":     "market",
    "Competitor Analysis": "competitor",
    "Risk Assessment":     "risk",
    "Recommendation":      "recommendation",
  };

  agents.forEach(a => {
    const agentName = a.agent_name || a.agent || "";
    const key  = KEY_MAP[agentName] || agentName.toLowerCase().replace(/\s+/g, "-");
    const card = document.getElementById(`agent-${key}`);
    if (!card) return;

    const summaryEl = card.querySelector(".agent-summary");
    const scoreEl   = card.querySelector(".agent-score");
    const numEl     = card.querySelector(".agent-score-num");

    if (summaryEl) summaryEl.textContent = a.summary || "";
    if (scoreEl)   scoreEl.innerHTML     = badge(a.label);
    if (numEl)     numEl.textContent     = a.score != null ? a.score : "—";
  });

  document.getElementById("analysis-section").style.display = "block";
  document.getElementById("no-analysis-msg").style.display  = "none";
}

// ---------------------------------------------------------------------------
// Run AI Analysis
// ---------------------------------------------------------------------------

document.getElementById("run-analysis-btn").addEventListener("click", async () => {
  if (!currentStartupId) return;

  const btn      = document.getElementById("run-analysis-btn");
  const progress = document.getElementById("analysis-progress");
  const errBox   = document.getElementById("analysis-error");

  btn.disabled           = true;
  btn.textContent        = "Running…";
  progress.style.display = "block";
  errBox.style.display   = "none";

  const res = await api(`/api/analyze/${currentStartupId}`, { method: "POST" });

  progress.style.display = "none";
  btn.disabled    = false;
  btn.textContent = "Run AI Analysis";

  if (!res) return;
  const data = await res.json();

  if (data.status === "success") {
    renderAnalysis({
      overall_score:  data.overall_score,
      risk_level:     data.risk_level,
      recommendation: data.recommendation,
      summary:        data.summary,
      created_at:     new Date().toISOString(),
      agent_results:  data.agent_results,
    });
  } else {
    errBox.textContent   = data.message || "Analysis failed. Please try again.";
    errBox.style.display = "block";
  }
});

// ---------------------------------------------------------------------------
// Error helper
// ---------------------------------------------------------------------------

function showProfileError(msg) {
  const el = document.getElementById("profile-error");
  if (el) { el.textContent = msg; el.style.display = "block"; }
}
