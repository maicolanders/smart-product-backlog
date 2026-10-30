from dataclasses import dataclass

from src.domain.services.estimation_rubric import UNCERTAINTY, rubric_for

MIN_VALUE = 1
MAX_VALUE = 5

# Un valor máximo en estos factores indica que no se sabe si la HU es viable:
# conviene un spike (investigación acotada) antes de comprometer Story Points.
SPIKE_FACTORS = ("experimentacion", UNCERTAINTY)
UNCERTAINTY_STEP = 0.15
# Tabla de calibración inicial (puntaje máximo de la banda → Story Points).
# Se ajusta al comparar con las estimaciones reales del equipo.
FIBONACCI_BANDS = ((6, 1), (9, 2), (12, 3), (16, 5), (21, 8), (27, 13))


@dataclass
class EffortResult:
    effort: float | None
    story_points: int | None
    needs_spike: bool


def factor_keys(story_type: str | None) -> tuple[str, ...]:
    return tuple(factor.key for factor in rubric_for(story_type))


def calculate_effort(values: dict[str, int | None], story_type: str | None) -> EffortResult:
    """Suma los factores base y la multiplica por la incertidumbre, que
    amplifica el esfuerzo de los demás en vez de sumarse como uno más.
    Si falta algún factor no hay puntaje: el equipo debe completarlo."""
    keys = factor_keys(story_type)
    if any(values.get(key) is None for key in keys):
        return EffortResult(effort=None, story_points=None, needs_spike=False)

    base = sum(values[key] for key in keys if key != UNCERTAINTY)
    effort = round(base * (1 + UNCERTAINTY_STEP * (values[UNCERTAINTY] - 1)), 2)

    story_points = next((sp for limit, sp in FIBONACCI_BANDS if effort <= limit), None)
    needs_spike = story_points is None or any(
        values.get(key) == MAX_VALUE for key in SPIKE_FACTORS
    )
    return EffortResult(
        effort=effort,
        story_points=None if needs_spike else story_points,
        needs_spike=needs_spike,
    )


# Siguiente valor Fibonacci tras la última banda: tamaño de una HU que la supera.
_BEYOND_LAST_BAND = 21


def job_size(effort: float | None, story_points: int | None) -> int | None:
    """Tamaño del trabajo para priorizar. Una HU spike no tiene SP
    comprometidos; se usa la banda que le correspondería por puntaje."""
    if story_points:
        return story_points
    if effort is None:
        return None
    return next((sp for limit, sp in FIBONACCI_BANDS if effort <= limit), _BEYOND_LAST_BAND)
