from src.domain.exceptions import ExternalServiceException
from src.domain.services.agent_client import EstimationResult, StoryToEstimate
from src.domain.services.effort_calculator import factor_keys
from src.domain.services.estimation_rubric import IA_RUBRIC, TRADITIONAL_RUBRIC
from src.infrastructure.ai.factor_parsing import (
    load_items,
    parse_confidence,
    parse_factors,
    parse_questions,
    rubric_text,
    story_lines,
)

_SYSTEM_PROMPT_TEMPLATE = (
    "Eres un líder técnico experto en estimación ágil. Vas a recibir el "
    "contexto de un proyecto y una lista de Historias de Usuario (HU), cada "
    "una con un id, su tipo (IA o Tradicional) y sus criterios de "
    "aceptación. Para cada HU, valora de 1 a 5 cada factor de su rúbrica "
    "(1 = bajo, 3 = medio, 5 = alto; 2 y 4 son intermedios) y justifícalo "
    "en una oración. No calcules ningún total: solo valora los factores.\n\n"
    "{rubrics}"
    "Si no tienes información suficiente para valorar un factor, NO lo "
    "inventes: deja su value en null y agrega en 'questions' una pregunta "
    "concreta para el equipo que te permitiría valorarlo. Si la HU trae "
    "respuestas del equipo a preguntas anteriores, úsalas. Indica también "
    "tu confianza general: baja, media o alta.\n\n"
    "Responde ÚNICAMENTE con un JSON válido, sin texto adicional antes ni "
    "después, exactamente con esta forma:\n"
    '{"estimations": [{"id": "<id de la historia>", "factors": {"<factor>": '
    '{"value": 1-5 o null, "justification": "string"}}, "questions": '
    '["string"], "confidence": "baja | media | alta"}]}'
)



# La rúbrica sale del dominio para que el agente y la UI usen las mismas anclas.
SYSTEM_PROMPT = _SYSTEM_PROMPT_TEMPLATE.replace(
    "{rubrics}",
    rubric_text("Rúbrica para HU de tipo IA", IA_RUBRIC)
    + rubric_text("Rúbrica para HU de tipo Tradicional", TRADITIONAL_RUBRIC),
)


def build_estimation_prompt(stories: list[StoryToEstimate], project_context: str) -> str:
    lines = [f"Contexto del proyecto:\n{project_context}\n", "Historias de Usuario a estimar:\n"]
    for story in stories:
        lines += story_lines(story, header="")
    return "\n".join(lines)


def parse_estimation_response(
    raw_text: str, story_types: dict[str, str | None]
) -> list[EstimationResult]:
    """story_types: id de cada historia enviada → su tipo, para saber qué
    rúbrica aplicar. Un factor ausente o fuera de rango queda en None."""
    results: list[EstimationResult] = []
    for item in load_items(raw_text, "estimations"):
        if not isinstance(item, dict):
            continue
        story_id = str(item.get("id", "")).strip()
        if story_id not in story_types:
            continue
        results.append(
            EstimationResult(
                story_id=story_id,
                factors=parse_factors(item.get("factors"), factor_keys(story_types[story_id])),
                questions=parse_questions(item.get("questions")),
                confidence=parse_confidence(item.get("confidence")),
            )
        )

    if not results:
        raise ExternalServiceException(
            "El agente de IA no estimó ninguna historia correctamente."
        )
    return results
