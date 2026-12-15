/**
 * common.js – Shared utilities loaded on every authenticated page.
 *
 * Exports (globals):
 *   api(path, options)   – fetch wrapper; redirects to login on 401
 *   escapeHtml(str)      – XSS-safe HTML encoding
 *   formatMoney(n)       – "$1.2M" / "$500K" etc.
 *   badge(value)         – coloured <span class="badge ...">
 *   loadCurrentUser()    – fills topbar name / initials; returns user object
 *   currentUser          – Promise<user object>
 *   logout()             – POST /api/logout then redirect
 */

// ---------------------------------------------------------------------------
// API helper
// ---------------------------------------------------------------------------

async function api(path, options = {}) {
  options.headers = Object.assign(
    { "Content-Type": "application/json" },
    options.headers || {}
  );
  if (options.body && typeof options.body !== "string") {
    options.body = JSON.stringify(options.body);
  }

  const res = await fetch(path, options);

  if (res.status === 401) {
    window.location.href = "/login.html";
    return null;
  }
  return res;
}

// ---------------------------------------------------------------------------
// XSS protection
// ---------------------------------------------------------------------------

function escapeHtml(str) {
  if (str == null) return "";
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

// ---------------------------------------------------------------------------
// Money formatter
// ---------------------------------------------------------------------------

function formatMoney(n) {
  if (n == null || n === "") return "—";
  const v = Number(n);
  if (isNaN(v)) return "—";
  if (v >= 1_000_000) return "$" + (v / 1_000_000).toFixed(1) + "M";
  if (v >= 1_000)     return "$" + (v / 1_000).toFixed(0) + "K";
  return "$" + v.toFixed(0);
}

// ---------------------------------------------------------------------------
// Badge helper
// ---------------------------------------------------------------------------

const BADGE_MAP = {
  // Risk levels
  Low:     "badge-success",
  Medium:  "badge-warning",
  High:    "badge-danger",
  // Recommendations
  Invest:  "badge-success",
  Monitor: "badge-warning",
  Avoid:   "badge-danger",
  // Growth labels
  "High Growth":       "badge-success",
  "High Potential":    "badge-success",
  "Moderate Potential":"badge-warning",
  "Low Potential":     "badge-danger",
  Stable:              "badge-warning",
  Declining:           "badge-danger",
  // Competition
  "Low Competition":    "badge-success",
  "Medium Competition": "badge-warning",
  "High Competition":   "badge-danger",
};

function badge(value) {
  if (value == null) return '<span class="badge badge-neutral">—</span>';
  const cls = BADGE_MAP[value] || "badge-neutral";
  return `<span class="badge ${escapeHtml(cls)}">${escapeHtml(value)}</span>`;
}

// ---------------------------------------------------------------------------
// Current user
// ---------------------------------------------------------------------------

async function loadCurrentUser() {
  const res = await api("/api/me");
  if (!res) return null;          // redirected to login
  const data = await res.json();
  if (data.status !== "success") return null;

  const u = data.user;
  const initials = ((u.first_name || "")[0] + (u.last_name || "")[0]).toUpperCase();
  const fullName = `${u.first_name} ${u.last_name}`;

  // Fill every element that carries these data attributes
  document.querySelectorAll("[data-user-name]").forEach(el => el.textContent = fullName);
  document.querySelectorAll("[data-user-role]").forEach(el => el.textContent = u.role || "");
  document.querySelectorAll("[data-user-initials]").forEach(el => el.textContent = initials);

  return u;
}

// Promise so pages can await it
const currentUser = loadCurrentUser();

// ---------------------------------------------------------------------------
// Logout
// ---------------------------------------------------------------------------

async function logout() {
  await api("/api/logout", { method: "POST" });
  window.location.href = "/login.html";
}
