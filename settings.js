/**
 * settings.js – Load and save user profile settings.
 * Requires common.js to be loaded first.
 */

(async function init() {
  const user = await currentUser;
  if (!user) return;

  document.getElementById("set-first-name").value    = user.first_name    || "";
  document.getElementById("set-last-name").value     = user.last_name     || "";
  document.getElementById("set-email").value         = user.email         || "";
  document.getElementById("set-organization").value  = user.organization  || "";
  document.getElementById("set-bio").value           = user.bio           || "";

  // Set role dropdown
  const roleSelect = document.getElementById("set-role");
  if (roleSelect) {
    for (const opt of roleSelect.options) {
      if (opt.value === user.role) { opt.selected = true; break; }
    }
  }
})();

// ---------------------------------------------------------------------------
// Save changes
// ---------------------------------------------------------------------------

const settingsForm = document.getElementById("settings-form");
if (settingsForm) {
  settingsForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const msgEl = document.getElementById("settings-msg");
    msgEl.style.display = "none";

    const body = {
      first_name:   document.getElementById("set-first-name").value.trim(),
      last_name:    document.getElementById("set-last-name").value.trim(),
      role:         document.getElementById("set-role").value,
      organization: document.getElementById("set-organization").value.trim(),
      bio:          document.getElementById("set-bio").value.trim(),
    };

    const res  = await api("/api/me", { method: "PUT", body });
    if (!res) return;
    const data = await res.json();

    msgEl.textContent    = data.status === "success" ? "Profile saved." : (data.message || "Save failed.");
    msgEl.className      = data.status === "success" ? "settings-msg-ok" : "settings-msg-err";
    msgEl.style.display  = "block";

    // Refresh topbar name
    if (data.status === "success") loadCurrentUser();
  });
}
