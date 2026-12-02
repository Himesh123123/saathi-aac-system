import pytest

from app.services.plantuml_service import PlantUMLValidationError, sanitize_source, validate_source


def test_markdown_fences_are_cleaned():
    raw = "```plantuml\n@startuml\nactor User\n(User logs in)\n@enduml\n```"
    assert sanitize_source(raw) == "@startuml\nactor User\n(User logs in)\n@enduml"


@pytest.mark.parametrize("source", ["", "actor User", "@startuml\nactor User"])
def test_missing_markers_are_rejected(source):
    with pytest.raises(PlantUMLValidationError):
        validate_source(source)


def test_external_includes_are_rejected():
    with pytest.raises(PlantUMLValidationError, match="includes"):
        validate_source("@startuml\n!includeurl https://example.test/x\n@enduml")
