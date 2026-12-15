"""
config.py – Application configuration loaded from .env

load_dotenv uses an explicit path relative to this file so it works
regardless of which directory you run python app.py from.
"""
import os
from dotenv import load_dotenv

# Always resolve .env relative to this file's directory (project root)
_HERE = os.path.dirname(os.path.abspath(__file__))
_ENV  = os.path.join(_HERE, ".env")
load_dotenv(_ENV, override=True)


class Config:
    SECRET_KEY  = os.environ.get("SECRET_KEY",    "dev-secret-change-in-production")
    DATABASE    = os.environ.get("DATABASE",       os.path.join(_HERE, "instance", "investment.db"))
    LLM_API_KEY = os.environ.get("GEMINI_API_KEY", "")
    LLM_TIMEOUT = 10  # seconds
