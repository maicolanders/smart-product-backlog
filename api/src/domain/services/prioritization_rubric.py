from dataclasses import dataclass

from src.domain.services.estimation_rubric import FactorRubric

BUSINESS_VALUE = "valor_negocio"

METHOD_MOSCOW = "MoSCoW"
METHOD_WSJF = "WSJF"
METHOD_VALUE_EFFORT = "valor_esfuerzo"

VALUE_RUBRIC = (
    FactorRubric(
        BUSINESS_VALUE,
        "Valor de negocio",
        "Mejora menor para pocos usuarios",
        "Beneficio claro para un grupo relevante de usuarios",
        "Funcionalidad esencial para el objetivo del producto",
    ),
    FactorRubric(
        "urgencia",
        "Urgencia",
        "Puede esperar sin impacto",
        "Retrasarla reduce su valor",
        "Bloquea un hito, una fecha límite o un compromiso",
    ),
    FactorRubric(
        "reduccion_riesgo",
        "Reducción de riesgo / habilitación",
        "No reduce riesgos ni habilita otras HU",
        "Reduce un riesgo moderado o desbloquea algunas HU",
        "Elimina un riesgo crítico o es prerrequisito de muchas HU",
    ),
)


@dataclass(frozen=True)
class MoscowCategory:
    key: str
    label: str
    description: str


# En orden de prioridad: Must primero.
MOSCOW_CATEGORIES = (
    MoscowCategory("Must", "Must have", "Imprescindible: sin ella la entrega no tiene sentido"),
    MoscowCategory("Should", "Should have", "Importante, pero la entrega funciona sin ella"),
    MoscowCategory("Could", "Could have", "Deseable si queda capacidad"),
    MoscowCategory("Won't", "Won't have", "Queda fuera de esta entrega"),
)


@dataclass(frozen=True)
class PrioritizationMethod:
    key: str
    label: str
    formula: str
    description: str


PRIORITIZATION_METHODS = (
    PrioritizationMethod(
        METHOD_WSJF,
        "WSJF",
        "(Valor de negocio + Urgencia + Reducción de riesgo) ÷ Story Points",
        "Weighted Shortest Job First: primero lo que entrega más valor, más "
        "urgente y que más riesgo reduce por cada punto de esfuerzo.",
    ),
    PrioritizationMethod(
        METHOD_VALUE_EFFORT,
        "Valor / Esfuerzo",
        "Valor de negocio ÷ Story Points",
        "Primero las HU que más valor entregan por cada punto de esfuerzo "
        "(quick wins).",
    ),
    PrioritizationMethod(
        METHOD_MOSCOW,
        "MoSCoW",
        "Categoría (Must → Should → Could → Won't); dentro de cada una, Valor ÷ Story Points",
        "Agrupa por necesidad para la entrega; dentro de cada categoría ordena "
        "por valor/esfuerzo.",
    ),
)
