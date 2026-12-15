"""
routes/analysis.py – Run analysis and retrieve results.

POST /api/analyze/<id>          – run orchestrator, persist results
GET  /api/startups/<id>/analysis – latest analysis with agent results
"""
import json
from flask import Blueprint, jsonify, session, current_app
from models import get_db, row_to_dict
from routes.auth import login_required

analysis_bp = Blueprint("analysis", __name__)


def _build_llm():
    """
    Return a callable(prompt) -> str backed by the Gemini API,
    or None if no API key is configured. Logs the reason on failure.
    """
    import logging
    log = logging.getLogger(__name__)

    api_key = current_app.config.get("LLM_API_KEY", "").strip()
    if not api_key or api_key in ("your-api-key-here", ""):
        log.warning("LLM: no API key configured — using rule-based summaries")
        return None

    try:
        import google.generativeai as genai
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-4-hydrogen")

        # Quick connectivity test — generate one token to surface auth errors early
        model.generate_content("hi", generation_config={"max_output_tokens": 1})

        def call(prompt: str) -> str:
            response = model.generate_content(prompt)
            return response.text.strip()

        log.info("LLM: Gemini gemini-4-hydrogen ready")
        return call

    except ImportError:
        log.error("LLM: google-generativeai not installed — run: pip install google-generativeai")
        return None
    except Exception as e:
        log.error("LLM: Gemini setup failed — %s", e)
        return None


@analysis_bp.route("/api/llm-status")
@login_required
def llm_status():
    """Quick check: is the LLM key valid and the library installed?"""
    api_key = current_app.config.get("LLM_API_KEY", "").strip()
    if not api_key or api_key in ("your-api-key-here", ""):
        return jsonify({"status": "success", "llm": False, "reason": "No API key in .env"})
    try:
        import google.generativeai as genai
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-4-hydrogen")
        resp = model.generate_content("Reply with the single word OK",
                                      generation_config={"max_output_tokens": 5})
        return jsonify({"status": "success", "llm": True,
                        "response": resp.text.strip()})
    except ImportError:
        return jsonify({"status": "success", "llm": False,
                        "reason": "google-generativeai not installed"})
    except Exception as e:
        return jsonify({"status": "success", "llm": False, "reason": str(e)})


# ---------------------------------------------------------------------------
# Run analysis
# ---------------------------------------------------------------------------

@analysis_bp.route("/api/analyze/<int:startup_id>", methods=["POST"])
@login_required
def analyze(startup_id):
    db = get_db()
    row = db.execute("SELECT * FROM startups WHERE id = ?", (startup_id,)).fetchone()
    if row is None:
        return jsonify({"status": "error", "message": "Startup not found"}), 404

    startup = row_to_dict(row)

    # Peer startups: same industry, different id
    peers = db.execute(
        "SELECT * FROM startups WHERE industry = ? AND id != ?",
        (startup["industry"], startup_id)
    ).fetchall()
    peer_list = [row_to_dict(p) for p in peers]

    # Run agents
    from agents.orchestrator import Orchestrator
    llm = _build_llm()
    orchestrator = Orchestrator(llm=llm)
    output = orchestrator.run(startup, peer_startups=peer_list)

    final = output["final"]
    results = output["results"]

    # Persist in a single transaction
    cur = db.execute(
        """INSERT INTO analyses
               (startup_id, user_id, overall_score, risk_level, recommendation, summary)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (
            startup_id,
            session["user_id"],
            final.get("overall_score"),
            final.get("risk_level"),
            final.get("recommendation"),
            final.get("summary", ""),
        )
    )
    analysis_id = cur.lastrowid

    for r in results:
        db.execute(
            """INSERT INTO agent_results
                   (analysis_id, agent_name, score, label, summary, details_json)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (
                analysis_id,
                r["agent"],
                r.get("score"),
                r.get("label"),
                r.get("summary"),
                json.dumps(r.get("details", {})),
            )
        )
    db.commit()

    # Normalise agent key: POST response uses "agent", GET uses "agent_name"
    # Expose both so the frontend works identically for both paths
    normalised = []
    for r in results:
        item = dict(r)
        item["agent_name"] = r.get("agent", r.get("agent_name", ""))
        normalised.append(item)

    return jsonify({
        "status": "success",
        "analysis_id": analysis_id,
        "overall_score": final.get("overall_score"),
        "risk_level": final.get("risk_level"),
        "recommendation": final.get("recommendation"),
        "summary": final.get("summary"),
        "agent_results": normalised,
        "log": output["log"],
    })


# ---------------------------------------------------------------------------
# Delete an analysis
# ---------------------------------------------------------------------------

@analysis_bp.route("/api/analyses/<int:analysis_id>", methods=["DELETE"])
@login_required
def delete_analysis(analysis_id):
    db = get_db()
    row = db.execute("SELECT id FROM analyses WHERE id = ?", (analysis_id,)).fetchone()
    if row is None:
        return jsonify({"status": "error", "message": "Analysis not found"}), 404

    db.execute("DELETE FROM agent_results WHERE analysis_id = ?", (analysis_id,))
    db.execute("DELETE FROM analyses WHERE id = ?", (analysis_id,))
    db.commit()
    return jsonify({"status": "success", "message": "Analysis deleted"})


# ---------------------------------------------------------------------------
# Download analysis as plain-text report
# ---------------------------------------------------------------------------

@analysis_bp.route("/api/analyses/<int:analysis_id>/download")
@login_required
def download_analysis(analysis_id):
    db = get_db()
    analysis = db.execute(
        """SELECT a.*, s.name AS startup_name, s.industry, s.stage, s.funding,
                  s.employees, s.growth_rate, s.founder, s.location
           FROM analyses a
           JOIN startups s ON s.id = a.startup_id
           WHERE a.id = ?""",
        (analysis_id,)
    ).fetchone()

    if analysis is None:
        return jsonify({"status": "error", "message": "Analysis not found"}), 404

    agent_rows = db.execute(
        "SELECT * FROM agent_results WHERE analysis_id = ? ORDER BY id",
        (analysis_id,)
    ).fetchall()

    a = row_to_dict(analysis)
    lines = [
        "=" * 60,
        "  INVESTMENT INTELLIGENCE PLATFORM",
        "  Analysis Report",
        "=" * 60,
        "",
        f"Startup        : {a['startup_name']}",
        f"Industry       : {a['industry']}",
        f"Stage          : {a['stage']}",
        f"Founder        : {a['founder']}",
        f"Location       : {a['location']}",
        f"Funding        : ${float(a['funding'] or 0)/1e6:.1f}M",
        f"Employees      : {a['employees']}",
        f"Growth Rate    : {a['growth_rate']}%",
        "",
        "-" * 60,
        f"Overall Score  : {a['overall_score']} / 100",
        f"Risk Level     : {a['risk_level']}",
        f"Recommendation : {a['recommendation']}",
        f"Date           : {a['created_at']}",
        "",
        "Summary:",
        a['summary'] or "—",
        "",
        "=" * 60,
        "  AGENT RESULTS",
        "=" * 60,
    ]

    for r in agent_rows:
        lines += [
            "",
            f"Agent   : {r['agent_name']}",
            f"Score   : {r['score']}",
            f"Label   : {r['label']}",
            f"Summary : {r['summary']}",
            "-" * 40,
        ]

    report_text = "\n".join(lines)

    from flask import Response
    filename = f"analysis_{a['startup_name'].replace(' ', '_')}_{analysis_id}.txt"
    return Response(
        report_text,
        mimetype="text/plain",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )


# ---------------------------------------------------------------------------
# All analyses (for reports page)
# ---------------------------------------------------------------------------

@analysis_bp.route("/api/analyses")
@login_required
def list_analyses():
    db = get_db()
    rows = db.execute(
        """SELECT a.id, a.overall_score, a.risk_level, a.recommendation,
                  a.summary, a.created_at,
                  s.id AS startup_id, s.name AS startup_name, s.industry
           FROM analyses a
           JOIN startups s ON s.id = a.startup_id
           ORDER BY a.id DESC"""
    ).fetchall()
    return jsonify({"status": "success", "analyses": [row_to_dict(r) for r in rows]})


# ---------------------------------------------------------------------------
# Latest analysis for a startup
# ---------------------------------------------------------------------------

@analysis_bp.route("/api/startups/<int:startup_id>/analysis")
@login_required
def get_analysis(startup_id):
    db = get_db()
    analysis = db.execute(
        """SELECT * FROM analyses
           WHERE startup_id = ?
           ORDER BY id DESC LIMIT 1""",
        (startup_id,)
    ).fetchone()

    if analysis is None:
        return jsonify({"status": "success", "analysis": None})

    analysis_dict = row_to_dict(analysis)

    agent_rows = db.execute(
        "SELECT * FROM agent_results WHERE analysis_id = ? ORDER BY id",
        (analysis_dict["id"],)
    ).fetchall()

    agents = []
    for a in agent_rows:
        d = row_to_dict(a)
        try:
            d["details"] = json.loads(d.get("details_json") or "{}")
        except (json.JSONDecodeError, TypeError):
            d["details"] = {}
        agents.append(d)

    analysis_dict["agent_results"] = agents
    return jsonify({"status": "success", "analysis": analysis_dict})
