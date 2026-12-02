from __future__ import annotations

from flask import current_app


class LLMServiceError(RuntimeError):
    pass


def generate_plantuml(prompt: str) -> str:
    """Call the official Google Gen AI SDK lazily so tests need no credentials or SDK."""
    api_key = current_app.config.get("GEMINI_API_KEY")
    if not api_key:
        raise LLMServiceError("Gemini is not configured. Add GEMINI_API_KEY to your environment and restart the app.")
    try:
        from google import genai
    except ImportError as exc:  # pragma: no cover - dependency failure is deployment-specific
        raise LLMServiceError("Google Gen AI SDK is unavailable. Install project requirements.") from exc
    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(model=current_app.config["GEMINI_MODEL"], contents=prompt)
        text = getattr(response, "text", None)
        if not text:
            raise LLMServiceError("Gemini returned no diagram source. Please try again.")
        return text
    except LLMServiceError:
        raise
    except Exception as exc:
        current_app.logger.warning("Gemini request failed: %s", exc)
        raise LLMServiceError("Gemini could not generate a diagram right now. Please try again.") from exc
