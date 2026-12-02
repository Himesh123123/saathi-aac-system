from __future__ import annotations

from flask import current_app

from .prompt_service import DIAGRAM_TYPES


class ValidationError(ValueError):
    pass


def require_json_object(value: object) -> dict:
    if not isinstance(value, dict):
        raise ValidationError("Request body must be a JSON object.")
    return value


def validate_description(value: object) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValidationError("Provide a non-empty system description.")
    text = value.strip()
    if len(text) > current_app.config["MAX_DESCRIPTION_LENGTH"]:
        raise ValidationError("The system description is too long.")
    return text


def validate_diagram_type(value: object) -> str:
    if value not in DIAGRAM_TYPES:
        raise ValidationError("diagram_type must be one of: use_case, class, sequence.")
    return str(value)


def validate_plantuml(value: object) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValidationError("Provide non-empty PlantUML source.")
    if len(value) > current_app.config["MAX_PLANTUML_LENGTH"]:
        raise ValidationError("PlantUML source is too long.")
    return value
