"""Exportación de las métricas Scrum a CSV: un archivo con una sección por
bloque (resumen, sprint en curso, sprints, integrantes, salud, bloqueos)."""

from datetime import date

from src.application.dtos.scrum import ScrumMetricsDTO
from src.presentation.api.v1.csv_export import to_csv

HEALTH_LABELS = {
    "colaboracion": "Colaboración",
    "carga_trabajo": "Carga de trabajo",
    "claridad_objetivos": "Claridad de objetivos",
    "motivacion": "Motivación",
    "calidad_tecnica": "Calidad técnica",
}
SPRINT_STATUS = {"planned": "Planificado", "active": "En curso", "closed": "Cerrado"}

Row = list[object]


def _value(value: object) -> object:
    if value is None:
        return ""
    if isinstance(value, bool):
        return "si" if value else "no"
    return value


def _section(title: str, header: Row, rows: list[Row]) -> list[Row]:
    return [[title], header, *[[_value(v) for v in row] for row in rows], []]


def _summary(metrics: ScrumMetricsDTO) -> list[Row]:
    flow, velocity, quality, team = metrics.flow, metrics.velocity, metrics.quality, metrics.team
    return [
        ["Velocidad promedio (SP)", velocity.average],
        ["Cumplimiento compromiso (%)", velocity.say_do_percent],
        ["Capacidad sugerida (SP)", velocity.suggested_capacity],
        ["WIP actual (HU)", flow.wip],
        ["Cycle time promedio (días)", flow.avg_cycle_days],
        ["Cycle time mediana (días)", flow.median_cycle_days],
        ["Throughput promedio (HU por sprint)", flow.avg_throughput],
        ["Aceptación en Review (%)", quality.acceptance_percent],
        ["HU aceptadas", quality.accepted],
        ["HU rechazadas", quality.rejected],
        ["Defectos", quality.defects],
        ["Defectos escapados", quality.escaped_defects],
        ["Defectos abiertos", quality.open_defects],
        ["Tasa de arrastre (%)", quality.carry_over_percent],
        ["Ánimo promedio (1-5)", team.avg_mood],
        ["Ánimo sprint anterior (1-5)", team.previous_mood],
    ]


def _active(metrics: ScrumMetricsDTO) -> list[Row]:
    active = metrics.active
    if not active:
        return []
    wip = {point.day: point.value for point in active.wip_trend}
    rows = _section(
        f"Sprint {active.number} en curso",
        ["Indicador", "Valor"],
        [
            ["Objetivo", active.goal],
            ["Inicio", active.start_date.isoformat()],
            ["Fin", active.end_date.isoformat()],
            ["SP comprometidos", active.total_points],
            ["SP completados", active.done_points],
            ["Avance (%)", active.progress_percent],
            ["Tiempo transcurrido (%)", active.elapsed_percent],
            ["Vencido", active.overdue],
        ],
    )
    rows += _section(
        "Burndown y WIP diario",
        ["Día", "SP restantes", "WIP"],
        [[p.day.isoformat(), p.value, wip.get(p.day)] for p in active.burndown],
    )
    if active.blockers:
        rows += _section(
            "Bloqueos reportados en la Daily",
            ["Día", "Integrante", "Bloqueo"],
            [[b.day.isoformat(), b.user_name, b.text] for b in active.blockers],
        )
    return rows


def metrics_to_csv(metrics: ScrumMetricsDTO, today: date) -> str:
    rows: list[Row] = [
        ["Métricas del equipo", metrics.project_name],
        ["Generado", today.isoformat()],
        [],
    ]
    rows += _section("Resumen", ["Indicador", "Valor"], _summary(metrics))
    rows += _active(metrics)
    rows += _section(
        "Sprints",
        [
            "Sprint", "Estado", "Objetivo", "Inicio", "Fin", "SP comprometidos",
            "SP completados", "HU completadas", "HU arrastre", "SP arrastre",
            "Aceptadas", "Rechazadas", "Defectos", "Escapados",
            "Cycle time (días)", "Ánimo (1-5)",
        ],
        [
            [
                s.number, SPRINT_STATUS.get(s.status, s.status), s.goal,
                s.start_date.isoformat(), s.end_date.isoformat(),
                s.committed_points or s.planned_points, s.completed_points,
                s.completed_stories, s.carry_over_stories, s.carry_over_points,
                s.accepted, s.rejected, s.defects, s.escaped_defects,
                s.avg_cycle_days, s.avg_mood,
            ]
            for s in metrics.sprints
        ],
    )
    rows += _section(
        "Integrantes",
        [
            "Integrante", "HU asignadas", "SP asignados", "WIP", "HU completadas",
            "SP completados", "Cycle time (días)", "Bloqueos", "Ánimo (1-5)", "Dailies",
        ],
        [
            [
                m.name, m.assigned_stories, m.assigned_points, m.wip, m.completed_stories,
                m.completed_points, m.avg_cycle_days, m.blockers, m.avg_mood, m.dailies,
            ]
            for m in metrics.members
        ],
    )
    rows += _section(
        "Salud del equipo (health check 1-5)",
        ["Dimensión", "Última retro", "Retro anterior"],
        [
            [HEALTH_LABELS.get(h.dimension, h.dimension), h.current, h.previous]
            for h in metrics.team.health
        ],
    )
    return to_csv(rows)
