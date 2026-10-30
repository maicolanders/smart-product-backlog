from dataclasses import dataclass

from src.domain.services.prioritization_rubric import (
    BUSINESS_VALUE,
    METHOD_MOSCOW,
    METHOD_WSJF,
    MOSCOW_CATEGORIES,
    PRIORITIZATION_METHODS,
    VALUE_RUBRIC,
)

METHODS = tuple(method.key for method in PRIORITIZATION_METHODS)
DEFAULT_METHOD = METHOD_WSJF

VALUE_FACTORS = tuple(factor.key for factor in VALUE_RUBRIC)
_MOSCOW_RANK = {category.key: rank for rank, category in enumerate(MOSCOW_CATEGORIES)}


@dataclass
class PriorityInput:
    story_id: str
    values: dict[str, int | None]
    moscow: str | None
    # Story Points de la etapa 3 (tamaño del trabajo); None si no hay.
    job_size: int | None


def priority_score(method: str, item: PriorityInput) -> float | None:
    """WSJF: (valor + urgencia + reducción de riesgo) / tamaño.
    Valor/Esfuerzo y MoSCoW: valor / tamaño (en MoSCoW solo desempata
    dentro de cada categoría). None si falta algún dato."""
    if not item.job_size:
        return None
    if method == METHOD_WSJF:
        if any(item.values.get(key) is None for key in VALUE_FACTORS):
            return None
        return round(sum(item.values[key] for key in VALUE_FACTORS) / item.job_size, 4)

    value = item.values.get(BUSINESS_VALUE)
    if value is None or (method == METHOD_MOSCOW and item.moscow not in _MOSCOW_RANK):
        return None
    return round(value / item.job_size, 4)


def rank_stories(method: str, items: list[PriorityInput]) -> list[tuple[str, float | None]]:
    """Ordena de más a menos prioritaria. Las HU a las que les falta algún
    dato van al final, en el orden recibido, hasta que se completen."""
    scored = [(item, priority_score(method, item)) for item in items]

    def sort_key(entry: tuple[PriorityInput, float | None]) -> tuple:
        item, score = entry
        if score is None:
            return (1, 0, 0)
        category = _MOSCOW_RANK[item.moscow] if method == METHOD_MOSCOW else 0
        return (0, category, -score)

    return [(item.story_id, score) for item, score in sorted(scored, key=sort_key)]
