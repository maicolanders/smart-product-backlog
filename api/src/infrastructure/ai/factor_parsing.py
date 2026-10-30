"""Piezas comunes de los prompts que valoran factores de 1 a 5 por HU
(estimación en la etapa 3 y priorización en la etapa 4)."""

import json
from typing import Any

from src.domain.exceptions import ExternalServiceException
from src.domain.models.estimation import CONFIDENCE_LEVELS, EstimationFactor
from src.domain.services.effort_calculator import MAX_VALUE, MIN_VALUE
from src.domain.services.estimation_rubric import FactorRubric
from src.infrastructure.ai.json_extraction import extract_json_object


def rubric_text(title: str, rubric: tuple[FactorRubric, ...]) -> str:
    lines = [f"{title}:"]
    lines += [f"- {f.key}: 1 = {f.low}; 3 = {f.mid}; 5 = {f.high}." for f in rubric]
    return "\n".join(lines) + "\n\n"


def story_lines(story: Any, header: str) -> list[str]:
    """Enunciado, criterios y respuestas del equipo de una HU para el prompt.
    `story` es un StoryToEstimate o StoryToPrioritize (mismos campos base)."""
    lines = [
        f"- id: {story.id} | tipo: {story.story_type or 'Tradicional'} | {header}"
        f"épica: {story.epic_title} | Como {story.role or '—'}, quiero "
        f"{story.need or '—'}, para {story.benefit or '—'}"
    ]
    lines += [f"    · Criterio: {criterion}" for criterion in story.acceptance_criteria]
    lines += [
        f"    · Pregunta: {item.question} → Respuesta del equipo: {item.answer}"
        for item in story.answered_questions
    ]
    return lines


def load_items(raw_text: str, root_key: str) -> list[Any]:
    try:
        data = json.loads(extract_json_object(raw_text))
    except json.JSONDecodeError as exc:
        raise ExternalServiceException(
            "El agente de IA no devolvió un JSON válido. Intenta de nuevo; "
            "si el problema persiste, prueba con otro modelo."
        ) from exc

    items = data.get(root_key) if isinstance(data, dict) else None
    if not isinstance(items, list):
        raise ExternalServiceException(
            "La respuesta del agente de IA no tiene la forma esperada "
            f"(falta '{root_key}')."
        )
    return items


def parse_text(raw: object) -> str | None:
    return str(raw or "").strip() or None


def _parse_value(raw: object) -> int | None:
    if isinstance(raw, bool) or not isinstance(raw, (int, float)):
        return None
    value = int(round(raw))
    return value if MIN_VALUE <= value <= MAX_VALUE else None


def parse_factors(raw: object, keys: tuple[str, ...]) -> list[EstimationFactor]:
    """Un factor ausente o fuera de rango queda en None."""
    raw_factors = raw if isinstance(raw, dict) else {}
    factors = []
    for key in keys:
        item = raw_factors.get(key)
        item = item if isinstance(item, dict) else {}
        factors.append(
            EstimationFactor(
                key=key,
                value=_parse_value(item.get("value")),
                justification=parse_text(item.get("justification")),
            )
        )
    return factors


def parse_questions(raw: object) -> list[str]:
    if not isinstance(raw, list):
        return []
    return [str(q).strip() for q in raw if str(q).strip()]


def parse_confidence(raw: object) -> str | None:
    confidence = str(raw or "").strip().lower()
    return confidence if confidence in CONFIDENCE_LEVELS else None
