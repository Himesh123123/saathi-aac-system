from __future__ import annotations

from flask import Blueprint, jsonify

from app.models import db
from app.models.diagram import Diagram

history_bp = Blueprint("history", __name__, url_prefix="/api/diagrams/history")


@history_bp.get("")
def list_history():
    diagrams = Diagram.query.order_by(Diagram.updated_at.desc()).all()
    return jsonify(success=True, diagrams=[diagram.as_dict() for diagram in diagrams])


@history_bp.get("/<int:diagram_id>")
def get_history(diagram_id: int):
    diagram = db.get_or_404(Diagram, diagram_id, description="The requested diagram was not found.")
    return jsonify(success=True, diagram=diagram.as_dict())


@history_bp.delete("/<int:diagram_id>")
def delete_history(diagram_id: int):
    diagram = db.get_or_404(Diagram, diagram_id, description="The requested diagram was not found.")
    db.session.delete(diagram)
    db.session.commit()
    return jsonify(success=True, deleted_id=diagram_id)
