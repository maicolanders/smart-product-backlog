from uuid import uuid4

from src.domain.models.epic import Epic
from src.domain.models.estimation import Estimation
from src.domain.models.prioritization import Prioritization
from src.domain.models.user_story import PRIORITIZED, UserStory
from src.domain.services.backlog_consolidator import BacklogItem, consolidate, summarize
from src.presentation.api.v1.smart_backlog import _csv_cell


def _epic(title):
    return Epic(id=uuid4(), project_id=uuid4(), title=title, description=None)


def _item(epic, priority, points, story_type="IA", moscow="Must", spike=False):
    story = UserStory(
        id=uuid4(),
        epic_id=epic.id,
        role="usuario",
        need="algo",
        benefit="valor",
        story_type=story_type,
        status=PRIORITIZED,
    )
    return BacklogItem(
        epic=epic,
        story=story,
        estimation=Estimation(
            id=uuid4(), story_id=story.id, story_points=points, needs_spike=spike
        ),
        prioritization=Prioritization(
            id=uuid4(), story_id=story.id, method="WSJF", moscow=moscow, priority=priority
        ),
    )


def test_consolidate_orders_epics_by_their_most_prioritary_story():
    login, reports = _epic("Login"), _epic("Reportes")
    items = [_item(reports, 3, 5), _item(login, 2, 3), _item(reports, 1, 8), _item(login, None, 2)]

    groups = consolidate(items)

    assert [g.epic.title for g in groups] == ["Reportes", "Login"]
    assert [i.priority for i in groups[0].items] == [1, 3]
    assert [i.priority for i in groups[1].items] == [2, None]
    assert groups[0].story_points == 13


def test_summarize_counts_types_moscow_and_spikes():
    epic = _epic("Core")
    groups = consolidate(
        [
            _item(epic, 1, 5, "IA", "Must"),
            _item(epic, 2, 3, "Tradicional", "Should", spike=True),
            _item(epic, 3, 2, "IA", "Must"),
        ]
    )

    summary = summarize(groups)

    assert summary.total_epics == 1
    assert summary.total_stories == 3
    assert summary.total_story_points == 10
    assert summary.spikes == 1
    assert summary.stories_by_type == {"IA": 2, "Tradicional": 1}
    assert summary.story_points_by_type == {"IA": 7, "Tradicional": 3}
    assert summary.stories_by_moscow == {"Must": 2, "Should": 1}


def test_csv_cell_neutralizes_formulas():
    assert _csv_cell("=HYPERLINK('x')") == "'=HYPERLINK('x')"
    assert _csv_cell("Como usuario") == "Como usuario"
    assert _csv_cell(5) == 5
