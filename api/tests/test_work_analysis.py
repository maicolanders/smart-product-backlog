from uuid import uuid4

from src.domain.models.epic import Epic
from src.domain.models.estimation import Estimation
from src.domain.models.prioritization import Prioritization
from src.domain.models.user_story import FINAL, UserStory
from src.domain.services.backlog_consolidator import BacklogItem
from src.domain.services.work_analysis import analyze_work, plan_sprints

EPIC = Epic(id=uuid4(), project_id=uuid4(), title="Core", description=None)


def _item(priority, points, moscow="Should", confidence="media", criteria=("ok",), adjusted=False):
    story = UserStory(
        id=uuid4(),
        epic_id=EPIC.id,
        role="usuario",
        need="algo",
        benefit="valor",
        story_type="Tradicional",
        status=FINAL,
        acceptance_criteria=list(criteria),
    )
    return BacklogItem(
        epic=EPIC,
        story=story,
        estimation=Estimation(
            id=uuid4(),
            story_id=story.id,
            story_points=points,
            confidence=confidence,
            adjusted_by_user=adjusted,
        ),
        prioritization=Prioritization(
            id=uuid4(), story_id=story.id, method="WSJF", moscow=moscow, priority=priority
        ),
    )


def test_plan_sprints_keeps_priority_order_and_velocity():
    items = [_item(3, 5), _item(1, 8), _item(2, 8), _item(4, 13)]

    sprints = plan_sprints(items, velocity=20)

    assert [[i.priority for i in s.items] for s in sprints] == [[1, 2], [3, 4]]
    assert [s.story_points for s in sprints] == [16, 18]


def test_oversized_story_takes_its_own_sprint():
    sprints = plan_sprints([_item(1, 3), _item(2, 40), _item(3, 3)], velocity=20)
    assert [s.story_points for s in sprints] == [3, 40, 3]


def test_analyze_work_reports_risks_and_must_scope():
    items = [
        _item(1, 8, moscow="Must"),
        _item(2, 13, moscow="Must", confidence="baja", adjusted=True),
        _item(3, 5, moscow="Could", criteria=()),
        _item(4, 30, moscow="Won't"),
    ]

    analysis = analyze_work(items, velocity=20, sprint_weeks=2)

    assert len(analysis.sprints) == 3
    assert analysis.total_weeks == 6
    assert analysis.must_sprints == 2
    assert len(analysis.low_confidence) == 1
    assert len(analysis.oversized) == 1
    assert len(analysis.without_criteria) == 1
    assert analysis.adjusted_percent == 25
    assert analysis.confidence_counts == {"media": 3, "baja": 1}
