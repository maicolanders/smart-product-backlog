from src.domain.exceptions import ExternalServiceException
from src.domain.services.agent_client import PrioritizationResult, StoryToPrioritize
from src.domain.services.priority_calculator import VALUE_FACTORS
from src.domain.services.prioritization_rubric import MOSCOW_CATEGORIES, VALUE_RUBRIC
from src.infrastructure.ai.factor_parsing import (
    load_items,
    parse_confidence,
    parse_factors,
    parse_questions,
    parse_text,
    rubric_text,
    story_lines,
)

_MOSCOW_KEYS = {category.key.lower(): category.key for category in MOSCOW_CATEGORIES}
_MOSCOW_TEXT = "\n".join(f"- {c.key}: {c.description}." for c in MOSCOW_CATEGORIES)

# La rúbrica sale del dominio para que el agente y la UI usen las mismas anclas.
SYSTEM_PROMPT = (
    "Eres un Product Owner experto en priorización ágil. Vas a recibir el "
    "contexto de un proyecto y una lista de Historias de Usuario (HU), cada "
    "una con un id, su tipo, su tamaño en Story Points y sus criterios de "
    "aceptación. Para cada HU, valora de 1 a 5 cada factor de valor (1 = "
    "bajo, 3 = medio, 5 = alto; 2 y 4 son intermedios), justifícalo en una "
    "oración y propone su categoría MoSCoW con una justificación breve. No "
    "calcules ningún puntaje ni orden: el tamaño ya está estimado y el "
    "sistema hace el cálculo.\n\n"
    + rubric_text("Factores de valor", VALUE_RUBRIC)
    + "Categorías MoSCoW:\n"
    + _MOSCOW_TEXT
    + "\n\n"
    "Si no tienes información suficiente para valorar un factor, NO lo "
    "inventes: deja su value en null y agrega en 'questions' una pregunta "
    "concreta para el Product Owner que te permitiría valorarlo. Si la HU "
    "trae respuestas del equipo a preguntas anteriores, úsalas. Indica "
    "también tu confianza general: baja, media o alta.\n\n"
    "Responde ÚNICAMENTE con un JSON válido, sin texto adicional antes ni "
    "después, exactamente con esta forma:\n"
    '{"prioritizations": [{"id": "<id de la historia>", "factors": {"<factor>": '
    '{"value": 1-5 o null, "justification": "string"}}, "moscow": '
    '"Must | Should | Could | Won\'t", "moscow_justification": "string", '
    '"questions": ["string"], "confidence": "baja | media | alta"}]}'
)


def build_prioritization_prompt(stories: list[StoryToPrioritize], project_context: str) -> str:
    lines = [
        f"Contexto del proyecto:\n{project_context}\n",
        "Historias de Usuario a priorizar:\n",
    ]
    for story in stories:
        size = f"{story.story_points} SP" if story.story_points else "sin estimar"
        lines += story_lines(story, header=f"tamaño: {size} | ")
    return "\n".join(lines)


def _parse_moscow(raw: object) -> str | None:
    return _MOSCOW_KEYS.get(str(raw or "").strip().lower().replace("’", "'"))


def parse_prioritization_response(
    raw_text: str, valid_story_ids: set[str]
) -> list[PrioritizationResult]:
    results: list[PrioritizationResult] = []
    for item in load_items(raw_text, "prioritizations"):
        if not isinstance(item, dict):
            continue
        story_id = str(item.get("id", "")).strip()
        if story_id not in valid_story_ids:
            continue
        results.append(
            PrioritizationResult(
                story_id=story_id,
                factors=parse_factors(item.get("factors"), VALUE_FACTORS),
                moscow=_parse_moscow(item.get("moscow")),
                moscow_justification=parse_text(item.get("moscow_justification")),
                questions=parse_questions(item.get("questions")),
                confidence=parse_confidence(item.get("confidence")),
            )
        )

    if not results:
        raise ExternalServiceException(
            "El agente de IA no priorizó ninguna historia correctamente."
        )
    return results
