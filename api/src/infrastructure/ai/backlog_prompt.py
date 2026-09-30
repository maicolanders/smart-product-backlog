import json
import re

from src.domain.exceptions import ExternalServiceException
from src.domain.services.agent_client import EpicDraft, StoryDraft

SYSTEM_PROMPT = (
    "Eres un analista de negocio experto en Scrum. A partir del material que "
    "se te entrega (transcripciones de entrevistas, documentos de "
    "requisitos, notas de reuniones con el cliente), identifica los "
    "requisitos del sistema y agrúpalos en Épicas. Para cada Épica, genera "
    "Historias de Usuario en formato 'Como [rol], quiero [necesidad], para "
    "[beneficio]'. Sé concreto y basado únicamente en el material entregado; "
    "no inventes funcionalidades que no estén sugeridas por el contenido.\n\n"
    "Responde ÚNICAMENTE con un JSON válido, sin texto adicional antes ni "
    "después, exactamente con esta forma:\n"
    '{"epics": [{"title": "string", "description": "string", '
    '"stories": [{"role": "string", "need": "string", "benefit": "string"}]}]}'
)


def build_user_prompt(corpus_text: str) -> str:
    return f"Material del proyecto:\n\n{corpus_text}"


def parse_backlog_response(raw_text: str) -> list[EpicDraft]:
    json_text = _extract_json_object(raw_text)
    try:
        data = json.loads(json_text)
    except json.JSONDecodeError as exc:
        raise ExternalServiceException(
            "El agente de IA no devolvió un JSON válido. Intenta de nuevo; "
            "si el problema persiste, prueba con otro modelo."
        ) from exc

    epics_data = data.get("epics")
    if not isinstance(epics_data, list):
        raise ExternalServiceException(
            "La respuesta del agente de IA no tiene la forma esperada (falta 'epics')."
        )

    epics: list[EpicDraft] = []
    for epic_data in epics_data:
        if not isinstance(epic_data, dict):
            continue
        stories = [
            StoryDraft(
                role=str(story.get("role", "")).strip(),
                need=str(story.get("need", "")).strip(),
                benefit=str(story.get("benefit", "")).strip(),
            )
            for story in epic_data.get("stories", [])
            if isinstance(story, dict)
        ]
        stories = [s for s in stories if s.role or s.need or s.benefit]
        title = str(epic_data.get("title", "")).strip()
        if not title or not stories:
            continue
        epics.append(
            EpicDraft(
                title=title,
                description=str(epic_data.get("description") or "").strip() or None,
                stories=stories,
            )
        )

    if not epics:
        raise ExternalServiceException(
            "El agente de IA no identificó ninguna épica/historia a partir "
            "del material entregado."
        )
    return epics


def _extract_json_object(raw_text: str) -> str:
    text = raw_text.strip()
    fenced = re.search(r"```(?:json)?\s*(\{.*\})\s*```", text, re.DOTALL)
    if fenced:
        return fenced.group(1)

    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        return text[start : end + 1]
    return text
