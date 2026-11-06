"""Etapa 5: consolida las HU priorizadas en el Smart Product Backlog,
organizado por épicas, y calcula sus indicadores para el dashboard."""

from dataclasses import dataclass, field

from src.domain.models.epic import Epic
from src.domain.models.estimation import Estimation
from src.domain.models.prioritization import Prioritization
from src.domain.models.user_story import UserStory


@dataclass
class BacklogItem:
    epic: Epic
    story: UserStory
    estimation: Estimation | None
    prioritization: Prioritization | None

    @property
    def priority(self) -> int | None:
        return self.prioritization.priority if self.prioritization else None

    @property
    def story_points(self) -> int:
        return (self.estimation.story_points or 0) if self.estimation else 0


@dataclass
class EpicBacklog:
    epic: Epic
    items: list[BacklogItem]

    @property
    def story_points(self) -> int:
        return sum(item.story_points for item in self.items)


@dataclass
class BacklogSummary:
    total_epics: int
    total_stories: int
    total_story_points: int
    spikes: int
    # Conteos por tipo de HU ('IA' | 'Tradicional') y por categoría MoSCoW.
    stories_by_type: dict[str, int] = field(default_factory=dict)
    story_points_by_type: dict[str, int] = field(default_factory=dict)
    stories_by_moscow: dict[str, int] = field(default_factory=dict)


def consolidate(items: list[BacklogItem]) -> list[EpicBacklog]:
    """Agrupa las HU por épica conservando el orden de prioridad: las épicas
    aparecen según su HU más prioritaria y, dentro de cada una, sus HU en
    orden. Las HU sin posición quedan al final."""
    ordered = sorted(items, key=lambda item: (item.priority is None, item.priority or 0))
    groups: dict[object, EpicBacklog] = {}
    for item in ordered:
        groups.setdefault(item.epic.id, EpicBacklog(epic=item.epic, items=[])).items.append(item)
    return list(groups.values())


def _count(values: list[str]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for value in values:
        counts[value] = counts.get(value, 0) + 1
    return counts


def summarize(groups: list[EpicBacklog]) -> BacklogSummary:
    items = [item for group in groups for item in group.items]
    story_points_by_type: dict[str, int] = {}
    for item in items:
        if item.story.story_type:
            story_points_by_type[item.story.story_type] = (
                story_points_by_type.get(item.story.story_type, 0) + item.story_points
            )

    return BacklogSummary(
        total_epics=len(groups),
        total_stories=len(items),
        total_story_points=sum(item.story_points for item in items),
        spikes=sum(1 for item in items if item.estimation and item.estimation.needs_spike),
        stories_by_type=_count([i.story.story_type for i in items if i.story.story_type]),
        story_points_by_type=story_points_by_type,
        stories_by_moscow=_count(
            [i.prioritization.moscow for i in items if i.prioritization and i.prioritization.moscow]
        ),
    )
