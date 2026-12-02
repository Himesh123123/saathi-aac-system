from __future__ import annotations

import base64
import requests
from flask import current_app


class RenderingError(RuntimeError):
    pass


def render(source: str, output_format: str = "png") -> dict:
    if output_format not in {"png", "svg"}:
        raise RenderingError("output_format must be png or svg.")
    url = f"{current_app.config['KROKI_BASE_URL'].rstrip('/')}/plantuml/{output_format}"
    try:
        response = requests.post(url, data=source.encode("utf-8"), headers={"Content-Type": "text/plain; charset=utf-8"}, timeout=current_app.config["REQUEST_TIMEOUT"])
    except requests.Timeout as exc:
        raise RenderingError("The diagram renderer timed out. Please try again.") from exc
    except requests.RequestException as exc:
        raise RenderingError("Could not reach the diagram renderer. Please try again later.") from exc
    if not response.ok:
        message = response.text[:1000].strip() or "The renderer rejected this PlantUML source."
        raise RenderingError(message)
    content_type = "image/png" if output_format == "png" else "image/svg+xml"
    encoded = base64.b64encode(response.content).decode("ascii")
    return {"format": output_format, "data_url": f"data:{content_type};base64,{encoded}"}
