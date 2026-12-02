from __future__ import annotations

from flask import Blueprint, current_app, jsonify, request

from app.models import db
from app.models.diagram import Diagram
from app.services import llm_service, plantuml_service, prompt_service, rendering_service
from app.services.validation_service import ValidationError, require_json_object, validate_description, validate_diagram_type, validate_plantuml

diagram_bp = Blueprint("diagrams", __name__, url_prefix="/api/diagrams")


def _json_error(message: str, status: int = 400):
    return jsonify(success=False, error=message), status


def _title(description: str) -> str:
    first_line = description.splitlines()[0].strip().replace("\n", " ")
    return (first_line[:77] + "…") if len(first_line) > 78 else first_line


def _render_with_corrections(source: str, diagram_type: str) -> tuple[str, dict | None, int, str | None]:
    """Render once and ask Gemini for at most two syntax repairs."""
    attempts = 0
    last_error = None
    for round_number in range(3):
        try:
            return source, rendering_service.render(source), attempts, None
        except rendering_service.RenderingError as exc:
            last_error = str(exc)
            if round_number == 2:
                break
            attempts += 1
            repaired = llm_service.generate_plantuml(prompt_service.correction_prompt(source, last_error, diagram_type))
            source = plantuml_service.validate_source(repaired, diagram_type)
    return source, None, attempts, last_error


@diagram_bp.post("/generate")
def generate():
    try:
        payload = require_json_object(request.get_json(silent=True))
        description = validate_description(payload.get("description"))
        diagram_type = validate_diagram_type(payload.get("diagram_type"))
        generated = llm_service.generate_plantuml(prompt_service.generation_prompt(description, diagram_type))
        source = plantuml_service.validate_source(generated, diagram_type)
        source, image, correction_attempts, render_error = _render_with_corrections(source, diagram_type)
    except ValidationError as exc:
        return _json_error(str(exc))
    except plantuml_service.PlantUMLValidationError as exc:
        return _json_error(f"Generated diagram was invalid: {exc}", 422)
    except llm_service.LLMServiceError as exc:
        return _json_error(str(exc), 503)

    if image is None:
        return jsonify(success=False, error=render_error, plantuml_code=source, diagram_type=diagram_type,
                       correction_attempts=correction_attempts, render_status="failed"), 422
    saved = Diagram(title=_title(description), description=description, diagram_type=diagram_type, plantuml_code=source)
    db.session.add(saved)
    db.session.commit()
    return jsonify(success=True, plantuml_code=source, diagram_type=diagram_type, rendered_diagram=image,
                   correction_attempts=correction_attempts, correction_required=correction_attempts > 0,
                   render_status="success", diagram_id=saved.id), 201


@diagram_bp.post("/render")
def rerender():
    try:
        payload = require_json_object(request.get_json(silent=True))
        source = plantuml_service.validate_source(validate_plantuml(payload.get("plantuml_code")))
        output_format = payload.get("output_format", "png")
        if output_format not in {"png", "svg"}:
            raise ValidationError("output_format must be png or svg.")
        image = rendering_service.render(source, output_format)
        return jsonify(success=True, rendered_diagram=image, render_status="success")
    except (ValidationError, plantuml_service.PlantUMLValidationError) as exc:
        return _json_error(str(exc))
    except rendering_service.RenderingError as exc:
        return _json_error(str(exc), 422)


@diagram_bp.get("/examples")
def examples():
    return jsonify(current_app.config["EXAMPLES"])
