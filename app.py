"""
app.py – Application factory.

Run with:  python app.py
"""
import logging
from flask import Flask, jsonify, send_from_directory
from config import Config
from models import init_db, close_db

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)


def create_app():
    app = Flask(
        __name__,
        static_folder="frontend",
        static_url_path=""
    )
    app.config.from_object(Config)

    # ------------------------------------------------------------------
    # Database lifecycle
    # ------------------------------------------------------------------
    with app.app_context():
        init_db()

    app.teardown_appcontext(close_db)

    # ------------------------------------------------------------------
    # Blueprints
    # ------------------------------------------------------------------
    from routes.auth import auth_bp
    from routes.startups import startups_bp
    from routes.analysis import analysis_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(startups_bp)
    app.register_blueprint(analysis_bp)

    # ------------------------------------------------------------------
    # Static frontend routes
    # ------------------------------------------------------------------
    @app.route("/")
    def home():
        return send_from_directory("frontend", "login.html")

    # ------------------------------------------------------------------
    # Health check
    # ------------------------------------------------------------------
    @app.route("/api/health")
    def health():
        return jsonify({"status": "success", "message": "Server is running"})

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True, port=5000)
