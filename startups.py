"""
routes/startups.py – Dashboard stats, startup CRUD and listing.
"""
from flask import Blueprint, request, jsonify, session
from models import get_db, row_to_dict
from routes.auth import login_required

startups_bp = Blueprint("startups", __name__)


# ---------------------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------------------

@startups_bp.route("/api/dashboard")
@login_required
def dashboard():
    db = get_db()

    total = db.execute("SELECT COUNT(*) FROM startups").fetchone()[0]

    # Latest analysis per startup via MAX(analyses.id)
    invest = db.execute("""
        SELECT COUNT(*) FROM analyses a
        WHERE a.id = (SELECT MAX(id) FROM analyses WHERE startup_id = a.startup_id)
        AND a.recommendation = 'Invest'
    """).fetchone()[0]

    high_potential = db.execute("""
        SELECT COUNT(*) FROM analyses a
        WHERE a.id = (SELECT MAX(id) FROM analyses WHERE startup_id = a.startup_id)
        AND a.overall_score >= 80
    """).fetchone()[0]

    risk_alerts = db.execute("""
        SELECT COUNT(*) FROM analyses a
        WHERE a.id = (SELECT MAX(id) FROM analyses WHERE startup_id = a.startup_id)
        AND a.risk_level = 'High'
    """).fetchone()[0]

    analyzed = db.execute("""
        SELECT COUNT(DISTINCT startup_id) FROM analyses
    """).fetchone()[0]

    # Industry distribution
    rows = db.execute("""
        SELECT industry, COUNT(*) AS count FROM startups GROUP BY industry ORDER BY count DESC
    """).fetchall()
    industry_distribution = [dict(r) for r in rows]

    return jsonify({
        "status": "success",
        "total_startups": total,
        "analyzed": analyzed,
        "investment_opportunities": invest,
        "high_potential": high_potential,
        "risk_alerts": risk_alerts,
        "industry_distribution": industry_distribution
    })


# ---------------------------------------------------------------------------
# List startups (with optional search and latest analysis fields)
# ---------------------------------------------------------------------------

@startups_bp.route("/api/startups")
@login_required
def list_startups():
    search = request.args.get("search", "").strip()
    db = get_db()

    if search:
        pattern = f"%{search}%"
        rows = db.execute("""
            SELECT s.*,
                   a.overall_score   AS latest_score,
                   a.risk_level,
                   a.recommendation,
                   a.created_at      AS analyzed_at
            FROM startups s
            LEFT JOIN analyses a
              ON a.id = (SELECT MAX(id) FROM analyses WHERE startup_id = s.id)
            WHERE s.name LIKE ? OR s.industry LIKE ?
            ORDER BY s.created_at DESC
        """, (pattern, pattern)).fetchall()
    else:
        rows = db.execute("""
            SELECT s.*,
                   a.overall_score   AS latest_score,
                   a.risk_level,
                   a.recommendation,
                   a.created_at      AS analyzed_at
            FROM startups s
            LEFT JOIN analyses a
              ON a.id = (SELECT MAX(id) FROM analyses WHERE startup_id = s.id)
            ORDER BY s.created_at DESC
        """).fetchall()

    startups = [row_to_dict(r) for r in rows]
    return jsonify({"status": "success", "count": len(startups), "startups": startups})


# ---------------------------------------------------------------------------
# Get one startup
# ---------------------------------------------------------------------------

@startups_bp.route("/api/startups/<int:startup_id>")
@login_required
def get_startup(startup_id):
    db = get_db()
    row = db.execute("""
        SELECT s.*,
               a.overall_score  AS latest_score,
               a.risk_level,
               a.recommendation,
               a.created_at     AS analyzed_at
        FROM startups s
        LEFT JOIN analyses a
          ON a.id = (SELECT MAX(id) FROM analyses WHERE startup_id = s.id)
        WHERE s.id = ?
    """, (startup_id,)).fetchone()

    if row is None:
        return jsonify({"status": "error", "message": "Startup not found"}), 404

    return jsonify({"status": "success", "startup": row_to_dict(row)})


# ---------------------------------------------------------------------------
# Create startup
# ---------------------------------------------------------------------------

@startups_bp.route("/api/startups", methods=["POST"])
@login_required
def create_startup():
    data = request.get_json(silent=True) or {}

    name     = (data.get("name") or "").strip()
    industry = (data.get("industry") or "").strip()

    if not name or not industry:
        return jsonify({"status": "error", "message": "Name and industry are required"}), 400

    # Validate numeric fields
    numeric_fields = ["founded_year", "funding", "employees", "revenue", "growth_rate"]
    for field in numeric_fields:
        val = data.get(field)
        if val not in (None, ""):
            try:
                v = float(val)
                if v < 0:
                    return jsonify({"status": "error", "message": f"{field} cannot be negative"}), 400
            except (TypeError, ValueError):
                return jsonify({"status": "error", "message": f"{field} must be a number"}), 400

    db = get_db()
    cur = db.execute("""
        INSERT INTO startups
            (name, industry, founder, location, founded_year, funding,
             employees, stage, revenue, growth_rate, description, competitors)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        name,
        industry,
        data.get("founder", ""),
        data.get("location", ""),
        data.get("founded_year") or None,
        data.get("funding") or None,
        data.get("employees") or None,
        data.get("stage", "Seed"),
        data.get("revenue") or None,
        data.get("growth_rate") or None,
        data.get("description", ""),
        data.get("competitors", "")
    ))
    db.commit()

    return jsonify({"status": "success", "id": cur.lastrowid}), 201
