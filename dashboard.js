/**
 * dashboard.js – Loads stats, chart, industry grid and startup table.
 * Requires common.js to be loaded first.
 */

// ---------------------------------------------------------------------------
// Stats cards
// ---------------------------------------------------------------------------

async function loadStats() {
  const res  = await api("/api/dashboard");
  if (!res) return;
  const data = await res.json();
  if (data.status !== "success") return;

  document.getElementById("stat-total").textContent        = data.total_startups   ?? "—";
  document.getElementById("stat-opportunities").textContent = data.investment_opportunities ?? "—";
  document.getElementById("stat-potential").textContent    = data.high_potential   ?? "—";
  document.getElementById("stat-risk").textContent         = data.risk_alerts      ?? "—";

  renderIndustryGrid(data.industry_distribution || []);
}

// ---------------------------------------------------------------------------
// Industry grid
// ---------------------------------------------------------------------------

function renderIndustryGrid(distribution) {
  const grid = document.getElementById("industry-grid");
  if (!grid) return;

  const total = distribution.reduce((s, d) => s + d.count, 0) || 1;
  grid.innerHTML = distribution.slice(0, 6).map(d => {
    const pct = Math.round((d.count / total) * 100);
    return `
      <div class="detail-box">
        <p>${escapeHtml(d.industry)}</p>
        <h4>${pct}%</h4>
      </div>`;
  }).join("");
}

// ---------------------------------------------------------------------------
// Chart (Chart.js via CDN)
// ---------------------------------------------------------------------------

function renderFundingChart(startups) {
  const canvas = document.getElementById("funding-chart");
  if (!canvas || !window.Chart) return;

  // Use up to 7 startups sorted by funding
  const sorted = [...startups]
    .filter(s => s.funding)
    .sort((a, b) => b.funding - a.funding)
    .slice(0, 7);

  new Chart(canvas, {
    type: "bar",
    data: {
      labels: sorted.map(s => s.name),
      datasets: [{
        label: "Funding ($M)",
        data:  sorted.map(s => +(s.funding / 1_000_000).toFixed(1)),
        backgroundColor: "rgba(108,99,255,0.7)",
        borderRadius: 6,
      }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: {
        x: { ticks: { color: "#aab3cf" }, grid: { display: false } },
        y: { ticks: { color: "#aab3cf" }, grid: { color: "#283252" } },
      },
    },
  });
}

// ---------------------------------------------------------------------------
// Startup table
// ---------------------------------------------------------------------------

async function loadStartups(search = "") {
  const url = "/api/startups" + (search ? `?search=${encodeURIComponent(search)}` : "");
  const res  = await api(url);
  if (!res) return [];
  const data = await res.json();
  if (data.status !== "success") return [];

  const tbody = document.getElementById("startup-table-body");
  if (!tbody) return data.startups;

  if (data.startups.length === 0) {
    tbody.innerHTML = `<tr><td colspan="6" style="text-align:center;color:#aab3cf;">No startups found</td></tr>`;
    return [];
  }

  tbody.innerHTML = data.startups.map(s => `
    <tr style="cursor:pointer" onclick="window.location.href='/startup_profile.html?id=${s.id}'">
      <td>${escapeHtml(s.name)}</td>
      <td>${escapeHtml(s.industry)}</td>
      <td>${formatMoney(s.funding)}</td>
      <td>${s.latest_score != null ? s.latest_score + "/100" : "—"}</td>
      <td>${badge(s.risk_level)}</td>
      <td>${badge(s.recommendation)}</td>
    </tr>`).join("");

  return data.startups;
}

// ---------------------------------------------------------------------------
// Add Startup modal
// ---------------------------------------------------------------------------

function openAddModal() {
  document.getElementById("add-modal").style.display = "flex";
}

function closeAddModal() {
  document.getElementById("add-modal").style.display = "none";
  document.getElementById("add-startup-form").reset();
  const err = document.getElementById("add-error");
  if (err) { err.textContent = ""; err.style.display = "none"; }
}

async function submitAddStartup(e) {
  e.preventDefault();
  const err = document.getElementById("add-error");
  err.style.display = "none";

  const form = document.getElementById("add-startup-form");
  const fd   = new FormData(form);
  const body = {};
  fd.forEach((v, k) => { if (v !== "") body[k] = v; });

  const res  = await api("/api/startups", { method: "POST", body });
  const data = await res.json();

  if (data.status === "success") {
    closeAddModal();
    window.location.href = `/startup_profile.html?id=${data.id}`;
  } else {
    err.textContent = data.message || "Failed to create startup";
    err.style.display = "block";
  }
}

// ---------------------------------------------------------------------------
// Search with debounce
// ---------------------------------------------------------------------------

let searchTimer;
function onSearch(e) {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(() => loadStartups(e.target.value.trim()), 300);
}

// ---------------------------------------------------------------------------
// Bootstrap
// ---------------------------------------------------------------------------

(async function init() {
  await loadStats();
  const startups = await loadStartups();
  renderFundingChart(startups);

  // Wire search
  const searchInput = document.getElementById("dashboard-search");
  if (searchInput) searchInput.addEventListener("input", onSearch);

  // Wire modal
  const addBtn = document.getElementById("add-startup-btn");
  if (addBtn) addBtn.addEventListener("click", openAddModal);

  const addForm = document.getElementById("add-startup-form");
  if (addForm) addForm.addEventListener("submit", submitAddStartup);

  const closeBtn = document.getElementById("modal-close");
  if (closeBtn) closeBtn.addEventListener("click", closeAddModal);

  // Close modal on backdrop click
  const modal = document.getElementById("add-modal");
  if (modal) {
    modal.addEventListener("click", (e) => {
      if (e.target === modal) closeAddModal();
    });
  }
})();
