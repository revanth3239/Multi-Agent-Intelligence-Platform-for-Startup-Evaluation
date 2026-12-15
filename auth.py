"""
routes/auth.py – Registration, login, logout and profile endpoints.

Session cookie auth via Flask's signed session (no Flask-Login).
Passwords hashed with werkzeug.security.
"""
from flask import Blueprint, request, jsonify, session
from werkzeug.security import generate_password_hash, check_password_hash
from models import get_db, row_to_dict
import functools

auth_bp = Blueprint("auth", __name__)


# ---------------------------------------------------------------------------
# Decorator used by every protected route
# ---------------------------------------------------------------------------

def login_required(f):
    """Return 401 JSON if the user is not logged in."""
    @functools.wraps(f)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return jsonify({"status": "error", "message": "Not logged in"}), 401
        return f(*args, **kwargs)
    return wrapper


# ---------------------------------------------------------------------------
# Register
# ---------------------------------------------------------------------------

@auth_bp.route("/api/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}

    first_name = (data.get("first_name") or "").strip()
    last_name  = (data.get("last_name") or "").strip()
    email      = (data.get("email") or "").strip().lower()
    password   = data.get("password") or ""

    if not first_name or not last_name or not email or not password:
        return jsonify({"status": "error", "message": "All fields are required"}), 400

    if len(password) < 6:
        return jsonify({"status": "error", "message": "Password must be at least 6 characters"}), 400

    db = get_db()
    existing = db.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()
    if existing:
        return jsonify({"status": "error", "message": "Email already registered"}), 409

    password_hash = generate_password_hash(password)
    cur = db.execute(
        "INSERT INTO users (first_name, last_name, email, password_hash) VALUES (?, ?, ?, ?)",
        (first_name, last_name, email, password_hash)
    )
    db.commit()

    session["user_id"] = cur.lastrowid
    return jsonify({"status": "success", "message": "Account created"}), 201


# ---------------------------------------------------------------------------
# Login
# ---------------------------------------------------------------------------

@auth_bp.route("/api/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    email    = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    db = get_db()
    user = db.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()

    if user is None or not check_password_hash(user["password_hash"], password):
        return jsonify({"status": "error", "message": "Invalid email or password"}), 401

    session["user_id"] = user["id"]
    return jsonify({"status": "success", "message": "Logged in"})


# ---------------------------------------------------------------------------
# Logout
# ---------------------------------------------------------------------------

@auth_bp.route("/api/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"status": "success", "message": "Logged out"})


# ---------------------------------------------------------------------------
# Current user (GET / UPDATE)
# ---------------------------------------------------------------------------

@auth_bp.route("/api/me", methods=["GET"])
@login_required
def me_get():
    db = get_db()
    user = db.execute(
        "SELECT id, first_name, last_name, email, role, organization, bio, created_at "
        "FROM users WHERE id = ?",
        (session["user_id"],)
    ).fetchone()
    if user is None:
        session.clear()
        return jsonify({"status": "error", "message": "User not found"}), 404
    return jsonify({"status": "success", "user": row_to_dict(user)})


@auth_bp.route("/api/me", methods=["PUT"])
@login_required
def me_put():
    data = request.get_json(silent=True) or {}
    db   = get_db()

    first_name   = (data.get("first_name") or "").strip()
    last_name    = (data.get("last_name") or "").strip()
    role         = data.get("role", "Investment Analyst")
    organization = data.get("organization", "")
    bio          = data.get("bio", "")

    if not first_name or not last_name:
        return jsonify({"status": "error", "message": "Name fields are required"}), 400

    db.execute(
        "UPDATE users SET first_name=?, last_name=?, role=?, organization=?, bio=? WHERE id=?",
        (first_name, last_name, role, organization, bio, session["user_id"])
    )
    db.commit()
    return jsonify({"status": "success", "message": "Profile updated"})
