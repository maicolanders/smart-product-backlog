import json

from src.domain.exceptions import ExternalServiceException
from src.domain.models.technical_spec import ApiEndpointSpec
from src.domain.services.agent_client import EpicSpecResult, EpicToSpecify, StorySpecResult
from src.infrastructure.ai.factor_parsing import parse_text
from src.infrastructure.ai.json_extraction import extract_json_object

_HTTP_METHODS = {"GET", "POST", "PUT", "PATCH", "DELETE"}

SYSTEM_PROMPT = (
    "Eres un arquitecto de software senior. Vas a recibir el contexto de un "
    "proyecto y una épica de su backlog final, con sus Historias de Usuario "
    "(HU) en orden de prioridad, su tipo (IA o Tradicional), sus Story Points "
    "y sus criterios de aceptación. Redacta la especificación técnica que un "
    "equipo (o un agente de código) necesita para empezar a implementar la "
    "épica:\n"
    "- overview: 2 a 4 oraciones con el objetivo técnico de la épica.\n"
    "- components: módulos o componentes a construir (frontend, backend, "
    "servicios de IA, integraciones), uno por elemento.\n"
    "- data_model: entidades con sus campos principales, una por elemento "
    "(p. ej. 'Pedido: id, cliente_id, total, estado').\n"
    "- api_endpoints: endpoints REST necesarios.\n"
    "- risks: riesgos técnicos o supuestos a validar.\n"
    "- stories: por cada HU, notas técnicas breves, tareas de desarrollo en "
    "orden de implementación y casos de prueba derivados de sus criterios de "
    "aceptación. Para las HU de tipo IA incluye la preparación de datos, la "
    "evaluación del modelo y el manejo de errores del modelo.\n\n"
    "Sé concreto y no inventes requisitos que no se desprendan de las HU; si "
    "algo es un supuesto, indícalo en risks.\n\n"
    "Responde ÚNICAMENTE con un JSON válido, sin texto adicional antes ni "
    "después, exactamente con esta forma:\n"
    '{"overview": "string", "components": ["string"], "data_model": ["string"], '
    '"api_endpoints": [{"method": "GET | POST | PUT | PATCH | DELETE", "path": '
    '"string", "description": "string"}], "risks": ["string"], "stories": '
    '[{"id": "<id de la historia>", "technical_notes": "string", "tasks": '
    '["string"], "tests": ["string"]}]}'
)


def build_spec_prompt(epic: EpicToSpecify, project_context: str) -> str:
    lines = [
        f"Contexto del proyecto:\n{project_context}\n",
        f"Épica: {epic.title}",
        f"Descripción: {epic.description or 'sin descripción'}\n",
        "Historias de Usuario:",
    ]
    for story in epic.stories:
        size = f"{story.story_points} SP" if story.story_points else "sin estimar"
        lines.append(
            f"- id: {story.id} | tipo: {story.story_type or 'Tradicional'} | {size} | "
            f"Como {story.role or '—'}, quiero {story.need or '—'}, para {story.benefit or '—'}"
        )
        lines += [f"    · Criterio: {criterion}" for criterion in story.acceptance_criteria]
    return "\n".join(lines)


def _text_list(raw: object) -> list[str]:
    if not isinstance(raw, list):
        return []
    return [text for item in raw if (text := parse_text(item))]


def _endpoints(raw: object) -> list[ApiEndpointSpec]:
    endpoints = []
    for item in raw if isinstance(raw, list) else []:
        if not isinstance(item, dict):
            continue
        method = str(item.get("method", "")).strip().upper()
        path = parse_text(item.get("path"))
        if method in _HTTP_METHODS and path:
            endpoints.append(
                ApiEndpointSpec(
                    method=method, path=path, description=parse_text(item.get("description")) or ""
                )
            )
    return endpoints


def parse_spec_response(raw_text: str, valid_story_ids: set[str]) -> EpicSpecResult:
    try:
        data = json.loads(extract_json_object(raw_text))
    except json.JSONDecodeError as exc:
        raise ExternalServiceException(
            "El agente de IA no devolvió un JSON válido. Intenta de nuevo; "
            "si el problema persiste, prueba con otro modelo."
        ) from exc

    overview = parse_text(data.get("overview")) if isinstance(data, dict) else None
    if not overview:
        raise ExternalServiceException(
            "La respuesta del agente de IA no tiene la forma esperada (falta 'overview')."
        )

    stories = []
    for item in data.get("stories") if isinstance(data.get("stories"), list) else []:
        story_id = str(item.get("id", "")).strip() if isinstance(item, dict) else ""
        if story_id not in valid_story_ids:
            continue
        stories.append(
            StorySpecResult(
                story_id=story_id,
                technical_notes=parse_text(item.get("technical_notes")),
                tasks=_text_list(item.get("tasks")),
                tests=_text_list(item.get("tests")),
            )
        )

    return EpicSpecResult(
        overview=overview,
        components=_text_list(data.get("components")),
        data_model=_text_list(data.get("data_model")),
        api_endpoints=_endpoints(data.get("api_endpoints")),
        risks=_text_list(data.get("risks")),
        stories=stories,
    )
