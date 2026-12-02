from __future__ import annotations

import json
import logging
from pathlib import Path

from flask import Flask, jsonify, render_template

from config import Config
from .models import db


def create_app(test_config: dict | None = None) -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)
    app.config["EXAMPLES"] = json.loads((Path(app.root_path).parent / "examples" / "system_descriptions.json").read_text(encoding="utf-8"))
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    db.init_app(app)
    with app.app_context():
        db.create_all()

    from .routes.diagram_routes import diagram_bp
    from .routes.history_routes import history_bp
    app.register_blueprint(diagram_bp)
    app.register_blueprint(history_bp)

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/history")
    def history_page():
        return render_template("history.html")

    @app.get("/health")
    def health():
        return jsonify(status="ok")

    @app.after_request
    def security_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        return response

    @app.errorhandler(413)
    def body_too_large(_error):
        return jsonify(success=False, error="Request body is too large."), 413

    @app.errorhandler(404)
    def not_found(_error):
        return jsonify(success=False, error="The requested resource was not found."), 404

    @app.errorhandler(500)
    def server_error(error):
        app.logger.exception("Unexpected server error: %s", error)
        return jsonify(success=False, error="The server could not complete this request."), 500

    if not app.debug:
        logging.getLogger("werkzeug").setLevel(logging.INFO)
    return app
