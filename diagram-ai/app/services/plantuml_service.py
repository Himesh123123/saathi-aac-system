"""Safe, lightweight PlantUML cleanup and validation; no source is executed locally."""
from __future__ import annotations

import re


class PlantUMLValidationError(ValueError):
    pass


def sanitize_source(source: str) -> str:
    source = source.strip()
    source = re.sub(r"^```(?:plantuml|puml|text)?\s*", "", source, flags=re.IGNORECASE)
    source = re.sub(r"\s*```$", "", source)
    start, end = source.find("@startuml"), source.rfind("@enduml")
    if start >= 0 and end >= start:
        source = source[start : end + len("@enduml")]
    return source.strip()


def validate_source(source: str, diagram_type: str | None = None) -> str:
    source = sanitize_source(source)
    if not source:
        raise PlantUMLValidationError("PlantUML source is empty.")
    if not source.startswith("@startuml") or not source.endswith("@enduml"):
        raise PlantUMLValidationError("PlantUML must start with @startuml and end with @enduml.")
    if source.count("@startuml") != 1 or source.count("@enduml") != 1:
        raise PlantUMLValidationError("PlantUML source must contain exactly one diagram.")
    # URL includes can make renderer fetch untrusted remote content.
    if re.search(r"!include(?:url|_many|_once)?\b", source, re.IGNORECASE):
        raise PlantUMLValidationError("External PlantUML includes are not allowed.")
    if diagram_type == "use_case" and not re.search(r"\b(actor|usecase|\([^\n]+\))", source, re.IGNORECASE):
        raise PlantUMLValidationError("The source does not look like a use case diagram.")
    if diagram_type == "class" and not re.search(r"\b(class|interface|enum|abstract)\b", source, re.IGNORECASE):
        raise PlantUMLValidationError("The source does not look like a class diagram.")
    if diagram_type == "sequence" and not re.search(r"\b(participant|actor|boundary|control|entity|database|collections)\b", source, re.IGNORECASE):
        raise PlantUMLValidationError("The source does not look like a sequence diagram.")
    return source
