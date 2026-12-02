from unittest.mock import patch

from app.models.diagram import Diagram

VALID_USE_CASE = "@startuml\nactor Customer\nrectangle Shop {\n(Customer places order)\n}\n@enduml"
VALID_CLASS = "@startuml\nclass Order {\n+ id: int\n}\n@enduml"


def test_home_page_loads(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"DiagramAI" in response.data


def test_empty_description_is_rejected(client):
    response = client.post("/api/diagrams/generate", json={"description": "", "diagram_type": "use_case"})
    assert response.status_code == 400
    assert b"non-empty" in response.data


def test_invalid_diagram_type_is_rejected(client):
    response = client.post("/api/diagrams/generate", json={"description": "A shop", "diagram_type": "component"})
    assert response.status_code == 400
    assert b"diagram_type" in response.data


def test_missing_gemini_credentials_is_clear(client, app):
    app.config["GEMINI_API_KEY"] = ""
    response = client.post("/api/diagrams/generate", json={"description": "A shop", "diagram_type": "use_case"})
    assert response.status_code == 503
    assert b"Gemini is not configured" in response.data


@patch("app.routes.diagram_routes.rendering_service.render", return_value={"format": "png", "data_url": "data:image/png;base64,eA=="})
@patch("app.routes.diagram_routes.llm_service.generate_plantuml", return_value=VALID_USE_CASE)
def test_successful_generation_saves_history(mock_llm, mock_render, client, app):
    response = client.post("/api/diagrams/generate", json={"description": "Customers place orders.", "diagram_type": "use_case"})
    assert response.status_code == 201
    assert response.json["success"] is True
    assert response.json["correction_attempts"] == 0
    with app.app_context():
        assert Diagram.query.count() == 1


@patch("app.routes.diagram_routes.rendering_service.render", side_effect=[Exception("not used")])
def test_render_route_reports_renderer_error(mock_render, client):
    # Render service exceptions are normally RenderingError; use that exact type to test the API boundary.
    from app.services.rendering_service import RenderingError
    mock_render.side_effect = RenderingError("Bad PlantUML")
    response = client.post("/api/diagrams/render", json={"plantuml_code": VALID_USE_CASE, "output_format": "png"})
    assert response.status_code == 422
    assert response.json["error"] == "Bad PlantUML"


@patch("app.routes.diagram_routes.llm_service.generate_plantuml", side_effect=[VALID_USE_CASE, VALID_USE_CASE])
@patch("app.routes.diagram_routes.rendering_service.render", side_effect=[__import__("app.services.rendering_service", fromlist=["RenderingError"]).RenderingError("syntax error"), {"format":"png", "data_url":"data:image/png;base64,eA=="}])
def test_automatic_correction_is_tracked(mock_render, mock_llm, client):
    response = client.post("/api/diagrams/generate", json={"description": "Customers place orders.", "diagram_type": "use_case"})
    assert response.status_code == 201
    assert response.json["correction_attempts"] == 1
    assert response.json["correction_required"] is True


@patch("app.routes.diagram_routes.llm_service.generate_plantuml", side_effect=[VALID_USE_CASE, VALID_USE_CASE, VALID_USE_CASE])
@patch("app.routes.diagram_routes.rendering_service.render")
def test_correction_stops_after_two_attempts(mock_render, mock_llm, client):
    from app.services.rendering_service import RenderingError
    mock_render.side_effect = RenderingError("syntax error")
    response = client.post("/api/diagrams/generate", json={"description": "Customers place orders.", "diagram_type": "use_case"})
    assert response.status_code == 422
    assert response.json["correction_attempts"] == 2
    assert mock_render.call_count == 3


def test_history_retrieval_and_deletion(client, app):
    with app.app_context():
        from app.models import db
        item = Diagram(title="Test diagram", description="Test description", diagram_type="class", plantuml_code=VALID_CLASS)
        db.session.add(item); db.session.commit(); item_id = item.id
    response = client.get("/api/diagrams/history")
    assert response.status_code == 200 and len(response.json["diagrams"]) == 1
    assert client.get(f"/api/diagrams/history/{item_id}").json["diagram"]["title"] == "Test diagram"
    assert client.delete(f"/api/diagrams/history/{item_id}").status_code == 200
    assert client.get("/api/diagrams/history").json["diagrams"] == []
