"""Spec técnica en Markdown: un único documento que un equipo o un agente de
código puede usar como punto de partida para implementar el backlog."""

from src.application.dtos.insights import EpicSpecDTO, TechnicalSpecResponseDTO
from src.application.dtos.smart_backlog import SmartBacklogStoryDTO


def _bullets(items: list[str]) -> list[str]:
    return [f"- {item}" for item in items] or ["- _Sin definir_"]


def _story_title(story: SmartBacklogStoryDTO) -> str:
    return f"Como {story.role or '—'}, quiero {story.need or '—'}, para {story.benefit or '—'}"


def _epic_section(number: int, epic: EpicSpecDTO) -> list[str]:
    lines = [f"## {number}. {epic.epic_title}", ""]
    if epic.epic_description:
        lines += [epic.epic_description, ""]
    if not epic.generated:
        return lines + ["_La especificación de esta épica aún no se ha generado._", ""]

    lines += ["### Objetivo técnico", "", epic.overview or "", ""]
    lines += ["### Componentes", "", *_bullets(epic.components), ""]
    lines += ["### Modelo de datos", "", *_bullets(epic.data_model), ""]
    lines += ["### Endpoints", ""]
    if epic.api_endpoints:
        lines += ["| Método | Ruta | Descripción |", "| --- | --- | --- |"]
        lines += [
            f"| {e.method} | `{e.path}` | {e.description.replace('|', '/')} |"
            for e in epic.api_endpoints
        ]
    else:
        lines.append("- _Sin endpoints_")
    lines += ["", "### Riesgos y supuestos", "", *_bullets(epic.risks), ""]

    lines += ["### Historias de usuario", ""]
    for item in epic.stories:
        story = item.story
        size = f"{story.story_points} SP" if story.story_points is not None else "sin estimar"
        lines += [
            f"#### P{story.priority or '—'} · {_story_title(story)}",
            "",
            f"Tipo: {story.story_type or 'Tradicional'} · {size} · MoSCoW: {story.moscow or '—'}",
            "",
        ]
        if item.technical_notes:
            lines += [item.technical_notes, ""]
        lines += ["**Criterios de aceptación**", "", *_bullets(story.acceptance_criteria), ""]
        lines += ["**Tareas**", ""]
        lines += [f"- [ ] {task}" for task in item.tasks] or ["- _Sin tareas_"]
        lines += ["", "**Pruebas**", "", *_bullets(item.tests), ""]
    return lines


def render_spec_markdown(spec: TechnicalSpecResponseDTO) -> str:
    lines = [f"# Especificación técnica — {spec.project_name}", ""]
    if spec.project_description:
        lines += [spec.project_description, ""]
    lines += [
        "> Generada a partir del Smart Product Backlog aprobado. Las épicas siguen el "
        "orden de prioridad del backlog.",
        "",
    ]
    for number, epic in enumerate(spec.epics, start=1):
        lines += _epic_section(number, epic)
    return "\n".join(lines).rstrip() + "\n"
