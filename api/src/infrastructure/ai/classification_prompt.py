import json

from src.domain.exceptions import ExternalServiceException
from src.domain.services.agent_client import ClassificationResult, StoryToClassify
from src.infrastructure.ai.json_extraction import extract_json_object

SYSTEM_PROMPT = (
    "Eres un analista de producto experto en Inteligencia Artificial. Vas a "
    "recibir una lista de Historias de Usuario (HU), cada una con un id. "
    "Para cada una, decide si su implementación requiere técnicas de IA/ML "
    "(procesamiento de lenguaje natural, visión por computador, "
    "recomendación, predicción, generación de contenido, etc.) — en ese "
    "caso clasifícala como 'IA' — o si es una funcionalidad convencional de "
    "software (CRUD, formularios, reportes, autenticación, etc.) — en ese "
    "caso clasifícala como 'Tradicional'. Da una justificación breve (una "
    "oración) para cada una.\n\n"
    "Responde ÚNICAMENTE con un JSON válido, sin texto adicional antes ni "
    "después, exactamente con esta forma:\n"
    '{"classifications": [{"id": "<id de la historia>", "type": "IA o Tradicional", '
    '"justification": "string"}]}'
)


def build_classification_prompt(stories: list[StoryToClassify]) -> str:
    lines = ["Historias de Usuario a clasificar:\n"]
    for story in stories:
        lines.append(
            f"- id: {story.id} | Como {story.role or '—'}, quiero "
            f"{story.need or '—'}, para {story.benefit or '—'}"
        )
    return "\n".join(lines)


def parse_classification_response(
    raw_text: str, valid_story_ids: set[str]
) -> list[ClassificationResult]:
    json_text = extract_json_object(raw_text)
    try:
        data = json.loads(json_text)
    except json.JSONDecodeError as exc:
        raise ExternalServiceException(
            "El agente de IA no devolvió un JSON válido. Intenta de nuevo; "
            "si el problema persiste, prueba con otro modelo."
        ) from exc

    items = data.get("classifications")
    if not isinstance(items, list):
        raise ExternalServiceException(
            "La respuesta del agente de IA no tiene la forma esperada "
            "(falta 'classifications')."
        )

    results: list[ClassificationResult] = []
    for item in items:
        if not isinstance(item, dict):
            continue
        story_id = str(item.get("id", "")).strip()
        story_type = str(item.get("type", "")).strip()
        if story_id not in valid_story_ids or story_type not in ("IA", "Tradicional"):
            continue
        results.append(
            ClassificationResult(
                story_id=story_id,
                type=story_type,
                justification=str(item.get("justification") or "").strip() or None,
            )
        )

    if not results:
        raise ExternalServiceException(
            "El agente de IA no clasificó ninguna historia correctamente."
        )
    return results
