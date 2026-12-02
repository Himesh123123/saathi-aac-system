"""Purpose-built prompts that keep the LLM focused on valid PlantUML."""
from __future__ import annotations

DIAGRAM_TYPES = {"use_case", "class", "sequence"}

_COMMON = """
Return only complete PlantUML source. It must begin with @startuml and end with @enduml.
Do not use Markdown fences, explanations, Mermaid, external includes, URLs, or unsupported syntax.
Keep the diagram readable and faithful to the description. Do not invent features that conflict with it.
"""

_INSTRUCTIONS = {
    "use_case": """
Create a UML use case diagram. Identify meaningful human or external actors and system use cases.
Put use cases in a named system boundary. Connect actors to use cases. Use <<include>> or <<extend>> only
where the relationship is genuinely useful; avoid a cluttered or speculative diagram.
""",
    "class": """
Create a UML class diagram. Identify the smallest useful set of domain classes. Give classes meaningful
attributes (with visibility) and operations where appropriate. Model inheritance, association, aggregation,
composition, and multiplicities only when supported by the description. Avoid artificial utility classes.
""",
    "sequence": """
Create a UML sequence diagram. Identify the actor and realistic participating services/components. Show a
chronological request/response flow with activation bars when useful. Use alt/else for genuine conditional
paths, opt for optional actions, and loop only where it improves accuracy.
""",
}

def generation_prompt(description: str, diagram_type: str) -> str:
    return f"{_COMMON}\n{_INSTRUCTIONS[diagram_type]}\nSystem description:\n{description.strip()}"


def correction_prompt(source: str, render_error: str, diagram_type: str) -> str:
    return f"""{_COMMON}
Repair the following {diagram_type} PlantUML source so it renders. Preserve its system meaning and diagram
type. The renderer reported: {render_error[:1500]}

Source to repair:
{source}
"""
