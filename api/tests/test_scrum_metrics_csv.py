import csv
import io
from datetime import date

from src.application.dtos.scrum import (
    FlowDTO,
    HealthDimensionDTO,
    MemberMetricsDTO,
    QualityDTO,
    ScrumMetricsDTO,
    SprintSummaryDTO,
    TeamHealthDTO,
    VelocityDTO,
)
from src.presentation.api.v1.scrum_metrics_csv import metrics_to_csv


def _metrics() -> ScrumMetricsDTO:
    return ScrumMetricsDTO(
        project_name="Mi proyecto",
        current_sprint_number=1,
        sprints=[
            SprintSummaryDTO(
                id="s1", number=1, goal="=HYPERLINK(\"x\")", status="closed",
                start_date=date(2026, 11, 2), end_date=date(2026, 11, 13),
                committed_points=20, planned_points=20, completed_points=15,
                completed_stories=4, carry_over_stories=1, carry_over_points=5,
                accepted=4, rejected=0, defects=2, escaped_defects=1,
                avg_cycle_days=2.5, avg_mood=4.0,
            )
        ],
        active=None,
        flow=FlowDTO(wip=0, avg_cycle_days=2.5, median_cycle_days=2.0, avg_throughput=4.0),
        velocity=VelocityDTO(average=15.0, say_do_percent=75, suggested_capacity=15),
        quality=QualityDTO(
            acceptance_percent=100, accepted=4, rejected=0, defects=2,
            escaped_defects=1, open_defects=1, carry_over_percent=20,
        ),
        team=TeamHealthDTO(
            avg_mood=4.0,
            previous_mood=None,
            health=[HealthDimensionDTO(dimension="motivacion", current=4.2, previous=None)],
        ),
        members=[
            MemberMetricsDTO(
                user_id="u1", name="Ana", assigned_stories=3, assigned_points=10, wip=0,
                completed_stories=3, completed_points=10, avg_cycle_days=2.0,
                blockers=1, avg_mood=4.0, dailies=5,
            )
        ],
    )


def _rows(content: str) -> list[list[str]]:
    assert content.startswith("﻿")
    return list(csv.reader(io.StringIO(content[1:])))


def test_metrics_csv_contains_every_section():
    rows = _rows(metrics_to_csv(_metrics(), date(2026, 11, 23)))
    assert rows[0] == ["Métricas del equipo", "Mi proyecto"]
    titles = {row[0] for row in rows if len(row) == 1}
    assert {"Resumen", "Sprints", "Integrantes", "Salud del equipo (health check 1-5)"} <= titles
    assert ["Velocidad promedio (SP)", "15.0"] in rows
    assert ["Ánimo sprint anterior (1-5)", ""] in rows
    assert ["Motivación", "4.2", ""] in rows
    assert any(row[:2] == ["Ana", "3"] for row in rows)


def test_metrics_csv_neutralizes_formulas():
    rows = _rows(metrics_to_csv(_metrics(), date(2026, 11, 23)))
    sprint = next(row for row in rows if row[:2] == ["1", "Cerrado"])
    assert sprint[2].startswith("'=")


def test_slugify_keeps_letters_without_accents():
    from src.presentation.api.v1.csv_export import slugify

    assert slugify("Tienda Ágil / Fase 2", "x") == "tienda-agil-fase-2"
    assert slugify("¡¿?!", "proyecto") == "proyecto"
