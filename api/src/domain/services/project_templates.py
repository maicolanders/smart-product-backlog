"""Catálogo de plantillas de proyecto: configuración inicial (tipo de
proyecto, método de priorización y una descripción guía) para arrancar un
proyecto nuevo sin partir de cero."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ProjectTemplate:
    key: str
    name: str
    summary: str
    project_type: str
    prioritization_method: str
    # Texto inicial de la descripción del proyecto; el usuario lo completa.
    description: str
    # Fuentes que conviene cargar para que la IA genere mejores HU.
    suggested_sources: tuple[str, ...]


PROJECT_TEMPLATES = (
    ProjectTemplate(
        key="mvp_web",
        name="MVP de producto web",
        summary="Define el alcance mínimo para salir al mercado y deja fuera lo accesorio.",
        project_type="web",
        prioritization_method="MoSCoW",
        description=(
            "MVP web para validar la propuesta de valor con usuarios reales. "
            "Público objetivo: ... Problema que resuelve: ..."
        ),
        suggested_sources=(
            "Entrevistas con usuarios",
            "Propuesta de valor o pitch",
            "Bocetos de pantallas",
        ),
    ),
    ProjectTemplate(
        key="app_movil",
        name="Aplicación móvil",
        summary="Ordena por costo de retraso para entregar primero lo que más valor genera.",
        project_type="mobile",
        prioritization_method="WSJF",
        description=(
            "Aplicación móvil (iOS/Android) para ... Usuarios principales: ... "
            "Funcionalidades clave: ..."
        ),
        suggested_sources=(
            "Reunión de levantamiento grabada",
            "Flujos o wireframes",
            "Requisitos no funcionales (offline, notificaciones)",
        ),
    ),
    ProjectTemplate(
        key="sistema_interno",
        name="Sistema interno o backoffice",
        summary="Automatiza procesos de la operación priorizando por valor frente a esfuerzo.",
        project_type="interno",
        prioritization_method="valor_esfuerzo",
        description=(
            "Sistema interno para el área de ... Proceso actual: ... "
            "Dolor principal a resolver: ..."
        ),
        suggested_sources=(
            "Manual o documentación del proceso actual",
            "Entrevistas con el área usuaria",
            "Reportes o formatos que se usan hoy",
        ),
    ),
    ProjectTemplate(
        key="producto_ia",
        name="Producto con componentes de IA",
        summary="Separa desde el inicio las HU de IA de las tradicionales y gestiona su incertidumbre.",
        project_type="web",
        prioritization_method="WSJF",
        description=(
            "Producto que incorpora IA para ... Datos disponibles: ... "
            "Decisiones que la IA apoyará: ..."
        ),
        suggested_sources=(
            "Descripción de los datos disponibles",
            "Casos de uso esperados de la IA",
            "Restricciones éticas o de privacidad",
        ),
    ),
    ProjectTemplate(
        key="evolucion_producto",
        name="Evolución de un producto existente",
        summary="Convierte feedback y deuda técnica en un backlog de mejoras ordenado.",
        project_type="otro",
        prioritization_method="valor_esfuerzo",
        description=(
            "Nueva versión de ... Problemas reportados: ... "
            "Objetivo de la versión: ..."
        ),
        suggested_sources=(
            "Feedback de usuarios o tickets de soporte",
            "Notas de la retrospectiva",
            "Métricas de uso",
        ),
    ),
)


def find_template(key: str) -> ProjectTemplate | None:
    return next((t for t in PROJECT_TEMPLATES if t.key == key), None)
