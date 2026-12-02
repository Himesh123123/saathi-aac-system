"""Configuration for DiagramAI."""
from __future__ import annotations

import os
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "development-only-change-me")
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR / 'instance' / 'diagram_ai.db'}")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    MAX_CONTENT_LENGTH = 128 * 1024
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
    GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
    KROKI_BASE_URL = os.getenv("KROKI_BASE_URL", "https://kroki.io")
    REQUEST_TIMEOUT = float(os.getenv("REQUEST_TIMEOUT", "20"))
    MAX_DESCRIPTION_LENGTH = 12_000
    MAX_PLANTUML_LENGTH = 40_000
