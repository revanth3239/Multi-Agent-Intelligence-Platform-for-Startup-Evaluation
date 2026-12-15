/**
 * reports.js – Live analyses table with delete and download.
 * Uses GET /api/analyses for the full list (all analyses, not just latest).
 * Requires common.js.
 */

async function loadReports() {
  const res  = await api("/api/analyses");
  if (!res) return;
  const data = await res.json();
  if (data.status !== "success") return;

  const tbody = document.getElementById("reports-table-body");
  const analyses = data.analyses || [];

  if (analyses.length === 0) {
    tbody.innerHTML = `<tr><td colspan="7" class="empty-row">
      No analyses yet — open a Startup Profile and click Run AI Analysis.
    </td></tr>`;
    return;
  }

  tbody.innerHTML = analyses.map(a => `
    <tr>
      <td>
        <a href="/startup_profile.html?id=${a.startup_id}" class="table-link">
          ${escapeHtml(a.startup_name)}
        </a>
      </td>
      <td style="color:var(--text-muted);">${escapeHtml(a.industry || "—")}</td>
      <td>${a.created_at ? new Date(a.created_at).toLocaleDateString() : "—"}</td>
      <td><strong>${a.overall_score != null ? a.overall_score + "/100" : "—"}</strong></td>
      <td>${badge(a.risk_level)}</td>
      <td>${badge(a.recommendation)}</td>
      <td>
        <div style="display:flex;gap:8px;">
          <a href="/api/analyses/${a.id}/download" class="secondary-btn"
             style="font-size:12px;padding:6px 12px;">
            ↓ Download
          </a>
          <button class="danger-btn" onclick="deleteAnalysis(${a.id})"
                  style="font-size:12px;padding:6px 12px;">
            Remove
          </button>
        </div>
      </td>
    </tr>`).join("");
}

async function deleteAnalysis(id) {
  if (!confirm("Remove this analysis? This cannot be undone.")) return;

  const res  = await api(`/api/analyses/${id}`, { method: "DELETE" });
  if (!res) return;
  const data = await res.json();

  if (data.status === "success") {
    loadReports();   // refresh table
  } else {
    alert(data.message || "Failed to delete analysis.");
  }
}

loadReports();
