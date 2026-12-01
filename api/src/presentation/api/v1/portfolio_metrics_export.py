"""Exportación consolidada de métricas Scrum para el dashboard."""

from __future__ import annotations

from datetime import date

from src.application.use_cases.get_scrum_metrics import ScrumMetricsReport
from src.presentation.api.v1.csv_export import to_csv


SPRINT_STATUS = {"planned": "Planificado", "active": "En curso", "closed": "Cerrado"}


def sprint_rows(reports: list[ScrumMetricsReport]) -> list[list[object]]:
    """Una fila por sprint, para comparar proyectos sin perder su contexto."""
    rows: list[list[object]] = []
    for report in sorted(reports, key=lambda item: item.project_name.casefold()):
        for sprint in sorted(report.metrics.sprints, key=lambda item: item.number):
            rows.append(
                [
                    report.project_name,
                    sprint.number,
                    SPRINT_STATUS.get(sprint.status, sprint.status),
                    sprint.goal or "",
                    sprint.start_date.isoformat(),
                    sprint.end_date.isoformat(),
                    sprint.committed_points or sprint.planned_points,
                    sprint.completed_points,
                    sprint.completed_stories,
                    sprint.carry_over_stories,
                    sprint.carry_over_points,
                    sprint.accepted,
                    sprint.rejected,
                    sprint.defects,
                    sprint.escaped_defects,
                    sprint.avg_cycle_days if sprint.avg_cycle_days is not None else "",
                    sprint.avg_mood if sprint.avg_mood is not None else "",
                ]
            )
    return rows


HEADER = [
    "Proyecto",
    "Sprint",
    "Estado",
    "Objetivo",
    "Inicio",
    "Fin",
    "SP comprometidos",
    "SP completados",
    "HU completadas",
    "HU arrastre",
    "SP arrastre",
    "Aceptadas",
    "Rechazadas",
    "Defectos",
    "Defectos escapados",
    "Cycle time (días)",
    "Ánimo (1-5)",
]


def portfolio_metrics_to_csv(reports: list[ScrumMetricsReport], today: date) -> str:
    return to_csv(
        [
            ["Métricas Scrum consolidadas"],
            ["Generado", today.isoformat()],
            ["Proyectos incluidos", len(reports)],
            [],
            HEADER,
            *sprint_rows(reports),
        ]
    )


def _pdf_text(value: object) -> str:
    # PDF básico usa Helvetica (WinAnsi/Latin-1); reemplazamos símbolos fuera
    # de ese juego para que un dato de usuario no invalide el archivo.
    return str(value).encode("latin-1", "replace").decode("latin-1")


def _pdf_escape(value: object) -> str:
    return _pdf_text(value).replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def _line(value: object, width: int = 112) -> str:
    text = _pdf_text(value).replace("\n", " ").replace("\r", " ")
    return text if len(text) <= width else f"{text[: width - 1]}…"


def _page_stream(lines: list[str]) -> bytes:
    commands = ["BT", "/F1 9 Tf", "42 800 Td", "12 TL"]
    for index, line in enumerate(lines):
        if index:
            commands.append("T*")
        commands.append(f"({_pdf_escape(line)}) Tj")
    commands.append("ET")
    return "\n".join(commands).encode("latin-1", "replace")


def portfolio_metrics_to_pdf(reports: list[ScrumMetricsReport], today: date) -> bytes:
    """Crea un PDF tabular ligero, sin depender de un binario externo."""
    lines = [
        "ReQubo · Métricas Scrum consolidadas",
        f"Generado: {today.isoformat()} · Proyectos incluidos: {len(reports)}",
        "",
        "Proyecto | Sprint | Estado | SP comprometidos | SP completados | HU | Defectos | Cycle time",
    ]
    for row in sprint_rows(reports):
        project, number, status, _goal, _start, _end, committed, completed, stories, _carry, _carry_points, _accepted, _rejected, defects, _escaped, cycle, _mood = row
        lines.append(
            _line(
                f"{project} | {number} | {status} | {committed} | {completed} | {stories} | {defects} | {cycle or '—'}"
            )
        )

    page_lines = 55
    pages = [lines[index : index + page_lines] for index in range(0, len(lines), page_lines)] or [[]]
    objects: list[bytes] = [b"<< /Type /Catalog /Pages 2 0 R >>"]
    page_ids: list[int] = []
    for page in pages:
        page_ids.append(len(objects) + 1)
        objects.append(b"")  # Se completa después de crear el stream.
        stream = _page_stream(page)
        objects.append(b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"\nendstream")
    kids = b" ".join(f"{page_id + 1} 0 R".encode() for page_id in page_ids)
    objects.insert(1, b"<< /Type /Pages /Kids [" + kids + b"] /Count " + str(len(page_ids)).encode() + b" >>")
    # La inserción del objeto Pages desplaza las referencias de cada página y stream.
    for index, page_id in enumerate(page_ids):
        actual_page_id = page_id + 1
        actual_stream_id = actual_page_id + 1
        objects[actual_page_id - 1] = (
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 842] "
            b"/Resources << /Font << /F1 << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> >> >> "
            + f"/Contents {actual_stream_id} 0 R >>".encode()
        )

    result = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = [0]
    for object_id, content in enumerate(objects, start=1):
        offsets.append(len(result))
        result.extend(f"{object_id} 0 obj\n".encode())
        result.extend(content)
        result.extend(b"\nendobj\n")
    xref = len(result)
    result.extend(f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode())
    for offset in offsets[1:]:
        result.extend(f"{offset:010d} 00000 n \n".encode())
    result.extend(
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    )
    return bytes(result)
