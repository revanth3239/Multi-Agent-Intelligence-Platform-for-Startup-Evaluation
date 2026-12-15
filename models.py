"""
models.py – SQLite database helpers using plain sqlite3 (no ORM).

All SQL uses ? placeholders. Call init_db() once at startup.
get_db() returns a connection bound to the Flask app context.
"""
import sqlite3
import os
from flask import g, current_app


# ---------------------------------------------------------------------------
# Connection management
# ---------------------------------------------------------------------------

def get_db():
    """Return a database connection for the current request context."""
    if "db" not in g:
        db_path = current_app.config["DATABASE"]
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        g.db = sqlite3.connect(db_path, detect_types=sqlite3.PARSE_DECLTYPES)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(e=None):
    """Close the connection at the end of the request."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


# ---------------------------------------------------------------------------
# Schema creation
# ---------------------------------------------------------------------------

def init_db():
    """Create all tables if they don't already exist."""
    db_path = current_app.config["DATABASE"]
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    db = sqlite3.connect(db_path)
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            first_name  TEXT NOT NULL,
            last_name   TEXT NOT NULL,
            email       TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role        TEXT NOT NULL DEFAULT 'Investment Analyst',
            organization TEXT,
            bio         TEXT,
            created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS startups (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            name         TEXT NOT NULL,
            industry     TEXT NOT NULL,
            founder      TEXT,
            location     TEXT,
            founded_year INTEGER,
            funding      REAL,
            employees    INTEGER,
            stage        TEXT,
            revenue      REAL,
            growth_rate  REAL,
            description  TEXT,
            competitors  TEXT,
            created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS analyses (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            startup_id      INTEGER NOT NULL REFERENCES startups(id),
            user_id         INTEGER NOT NULL REFERENCES users(id),
            overall_score   INTEGER,
            risk_level      TEXT,
            recommendation  TEXT,
            summary         TEXT,
            created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS agent_results (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            analysis_id INTEGER NOT NULL REFERENCES analyses(id),
            agent_name  TEXT NOT NULL,
            score       INTEGER,
            label       TEXT,
            summary     TEXT,
            details_json TEXT
        );
    """)
    db.commit()
    db.close()


# ---------------------------------------------------------------------------
# Utility
# ---------------------------------------------------------------------------

def row_to_dict(row):
    """Convert a sqlite3.Row to a plain dict (or return None for None)."""
    if row is None:
        return None
    return dict(row)
