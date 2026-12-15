/**
 * auth.js – Handles login and registration forms.
 * Loaded on login.html and register.html only (no common.js needed).
 */

// ---------------------------------------------------------------------------
// Generic form error display
// ---------------------------------------------------------------------------

function showError(elementId, msg) {
  const el = document.getElementById(elementId);
  if (el) {
    el.textContent = msg;
    el.style.display = "block";
  }
}

function clearError(elementId) {
  const el = document.getElementById(elementId);
  if (el) {
    el.textContent = "";
    el.style.display = "none";
  }
}

// ---------------------------------------------------------------------------
// Login form
// ---------------------------------------------------------------------------

const loginForm = document.getElementById("login-form");
if (loginForm) {
  loginForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    clearError("login-error");

    const email    = document.getElementById("login-email").value.trim();
    const password = document.getElementById("login-password").value;

    const res  = await fetch("/api/login", {
      method:  "POST",
      headers: { "Content-Type": "application/json" },
      body:    JSON.stringify({ email, password }),
    });
    const data = await res.json();

    if (data.status === "success") {
      window.location.href = "/dashboard.html";
    } else {
      showError("login-error", data.message || "Login failed");
    }
  });
}

// ---------------------------------------------------------------------------
// Register form
// ---------------------------------------------------------------------------

const registerForm = document.getElementById("register-form");
if (registerForm) {
  registerForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    clearError("register-error");

    const first_name = document.getElementById("reg-first-name").value.trim();
    const last_name  = document.getElementById("reg-last-name").value.trim();
    const email      = document.getElementById("reg-email").value.trim();
    const password   = document.getElementById("reg-password").value;
    const confirm    = document.getElementById("reg-confirm").value;

    if (password !== confirm) {
      showError("register-error", "Passwords do not match");
      return;
    }

    const res  = await fetch("/api/register", {
      method:  "POST",
      headers: { "Content-Type": "application/json" },
      body:    JSON.stringify({ first_name, last_name, email, password }),
    });
    const data = await res.json();

    if (data.status === "success") {
      window.location.href = "/dashboard.html";
    } else {
      showError("register-error", data.message || "Registration failed");
    }
  });
}
