from dataclasses import dataclass

from src.domain.models.user_story import TYPE_IA

UNCERTAINTY = "incertidumbre"


@dataclass(frozen=True)
class FactorRubric:
    key: str
    label: str
    # Anclas de la escala: 1 = bajo, 3 = medio, 5 = alto (2 y 4 son intermedios).
    low: str
    mid: str
    high: str


IA_RUBRIC = (
    FactorRubric(
        "complejidad_tecnica",
        "Complejidad técnica",
        "Uso de un modelo mediante API sencilla",
        "Integración de varios componentes",
        "Arquitectura compleja, múltiples modelos o agentes",
    ),
    FactorRubric(
        "datos",
        "Datos",
        "Datos disponibles y preparados",
        "Requieren transformación",
        "Datos escasos, inconsistentes o difíciles de obtener",
    ),
    FactorRubric(
        "experimentacion",
        "Experimentación",
        "Configuración conocida",
        "Varias pruebas y ajustes",
        "Experimentación extensa sin solución comprobada",
    ),
    FactorRubric(
        "validacion",
        "Validación",
        "Pruebas sencillas y criterios claros",
        "Requiere métricas y revisión humana",
        "Evaluación compleja, repetida y especializada",
    ),
    FactorRubric(
        UNCERTAINTY,
        "Incertidumbre",
        "Tecnología y resultado conocidos",
        "Existen riesgos moderados",
        "Alta incertidumbre sobre viabilidad y calidad",
    ),
)

TRADITIONAL_RUBRIC = (
    FactorRubric(
        "complejidad_tecnica",
        "Complejidad técnica",
        "CRUD o lógica simple",
        "Reglas de negocio con varios casos",
        "Lógica compleja, concurrencia o rendimiento crítico",
    ),
    FactorRubric(
        "integraciones",
        "Integraciones",
        "Sin dependencias externas",
        "Una API o módulo interno",
        "Varios sistemas externos o poco documentados",
    ),
    FactorRubric(
        "ui_ux",
        "UI / UX",
        "Sin interfaz o una vista simple",
        "Formularios con validaciones y estados",
        "Interacciones complejas o varias vistas nuevas",
    ),
    FactorRubric(
        "pruebas",
        "Pruebas",
        "Pruebas unitarias simples",
        "Pruebas de integración",
        "Pruebas extensas, de seguridad o con muchos escenarios",
    ),
    FactorRubric(
        UNCERTAINTY,
        "Incertidumbre",
        "Requisito y solución claros",
        "Existen riesgos moderados",
        "Requisito ambiguo o solución desconocida",
    ),
)


def rubric_for(story_type: str | None) -> tuple[FactorRubric, ...]:
    return IA_RUBRIC if story_type == TYPE_IA else TRADITIONAL_RUBRIC
