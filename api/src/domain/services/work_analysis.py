"""Análisis del trabajo a realizar sobre el backlog final: plan de sprints
según la velocidad del equipo, riesgos y calidad de la estimación."""

from dataclasses import dataclass, field

from src.domain.services.backlog_consolidator import BacklogItem

DEFAULT_VELOCITY = 20
DEFAULT_SPRINT_WEEKS = 2
MUST = "Must"
LOW_CONFIDENCE = "baja"


@dataclass
class Sprint:
    number: int
    items: list[BacklogItem] = field(default_factory=list)

    @property
    def story_points(self) -> int:
        return sum(item.story_points for item in self.items)


@dataclass
class WorkAnalysis:
    velocity: int
    sprint_weeks: int
    sprints: list[Sprint]
    # Sprints necesarios para terminar todas las HU Must (alcance mínimo).
    must_sprints: int
    spikes: list[BacklogItem]
    low_confidence: list[BacklogItem]
    # HU más grandes que la velocidad: conviene dividirlas antes del sprint.
    oversized: list[BacklogItem]
    without_criteria: list[BacklogItem]
    # Porcentaje de HU cuya estimación o prioridad ajustó el equipo.
    adjusted_percent: int
    confidence_counts: dict[str, int]

    @property
    def total_weeks(self) -> int:
        return len(self.sprints) * self.sprint_weeks


def plan_sprints(items: list[BacklogItem], velocity: int) -> list[Sprint]:
    """Reparte las HU en sprints respetando el orden de prioridad: una HU
    pasa al siguiente sprint si no cabe en el actual. Una HU más grande
    que la velocidad ocupa un sprint propio."""
    ordered = sorted(items, key=lambda item: (item.priority is None, item.priority or 0))
    sprints: list[Sprint] = []
    current = Sprint(number=1)
    for item in ordered:
        if current.items and current.story_points + item.story_points > velocity:
            sprints.append(current)
            current = Sprint(number=current.number + 1)
        current.items.append(item)
    if current.items:
        sprints.append(current)
    return sprints


def _confidence(item: BacklogItem) -> str | None:
    return item.estimation.confidence if item.estimation else None


def analyze_work(
    items: list[BacklogItem],
    velocity: int = DEFAULT_VELOCITY,
    sprint_weeks: int = DEFAULT_SPRINT_WEEKS,
) -> WorkAnalysis:
    sprints = plan_sprints(items, velocity)
    must_ids = {
        item.story.id
        for item in items
        if item.prioritization and item.prioritization.moscow == MUST
    }
    must_sprints = max(
        (s.number for s in sprints if any(i.story.id in must_ids for i in s.items)),
        default=0,
    )
    adjusted = [
        item
        for item in items
        if (item.estimation and item.estimation.adjusted_by_user)
        or (item.prioritization and item.prioritization.adjusted_by_user)
    ]
    confidence_counts: dict[str, int] = {}
    for item in items:
        if level := _confidence(item):
            confidence_counts[level] = confidence_counts.get(level, 0) + 1

    return WorkAnalysis(
        velocity=velocity,
        sprint_weeks=sprint_weeks,
        sprints=sprints,
        must_sprints=must_sprints,
        spikes=[i for i in items if i.estimation and i.estimation.needs_spike],
        low_confidence=[i for i in items if _confidence(i) == LOW_CONFIDENCE],
        oversized=[i for i in items if i.story_points > velocity],
        without_criteria=[i for i in items if not i.story.acceptance_criteria],
        adjusted_percent=round(len(adjusted) * 100 / len(items)) if items else 0,
        confidence_counts=confidence_counts,
    )
