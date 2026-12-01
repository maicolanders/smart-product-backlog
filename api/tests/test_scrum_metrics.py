import uuid
from datetime import UTC, date, datetime

from src.domain.models.ceremony import DAILY, RETRO, Ceremony, DailyEntry, HealthScore
from src.domain.models.defect import Defect
from src.domain.models.sprint import (
    ACCEPTED,
    ACTIVE,
    CLOSED,
    DONE,
    IN_PROGRESS,
    REJECTED,
    REVIEW,
    TODO,
    Sprint,
    SprintItem,
    SprintItemEvent,
)
from src.domain.services.scrum_metrics import ScrumData, compute_scrum_metrics, cycle_days

ALICE, BOB = uuid.uuid4(), uuid.uuid4()


def at(day: int, hour: int = 12) -> datetime:
    return datetime(2026, 11, day, hour, tzinfo=UTC)


def sprint(number: int, status: str, start: int, end: int, committed: int = 0) -> Sprint:
    return Sprint(
        id=uuid.uuid4(),
        project_id=uuid.uuid4(),
        number=number,
        goal=None,
        start_date=date(2026, 11, start),
        end_date=date(2026, 11, end),
        status=status,
        committed_points=committed,
    )


def item(s: Sprint, points: int, status: str = TODO, **kwargs) -> SprintItem:
    return SprintItem(
        id=uuid.uuid4(),
        sprint_id=s.id,
        story_id=uuid.uuid4(),
        story_points=points,
        board_status=status,
        **kwargs,
    )


def data(sprints, items, today=date(2026, 11, 20), **kwargs) -> ScrumData:
    defaults = dict(
        events=[],
        ceremonies=[],
        daily_entries=[],
        health_scores=[],
        defects=[],
        assignees={},
        member_ids=[],
    )
    defaults.update(kwargs)
    return ScrumData(sprints=sprints, items=items, today=today, **defaults)


def test_cycle_days_only_for_done_items():
    s = sprint(1, ACTIVE, 1, 14)
    done = item(s, 3, DONE, started_at=at(2), done_at=at(4))
    doing = item(s, 3, IN_PROGRESS, started_at=at(2))
    assert cycle_days(done) == 2.0
    assert cycle_days(doing) is None


def test_velocity_say_do_and_carry_over_from_closed_sprints():
    s1 = sprint(1, CLOSED, 1, 7, committed=10)
    s2 = sprint(2, CLOSED, 8, 14, committed=10)
    items = [
        item(s1, 5, DONE, review_result=ACCEPTED, started_at=at(1), done_at=at(3)),
        item(s1, 5, IN_PROGRESS, started_at=at(2)),  # arrastre
        item(s2, 8, DONE, started_at=at(8), done_at=at(9)),
        item(s2, 2, DONE, review_result=REJECTED, started_at=at(8), done_at=at(10)),
    ]
    metrics = compute_scrum_metrics(data([s1, s2], items))

    assert [s.completed_points for s in metrics.sprints] == [5, 8]
    assert metrics.sprints[0].carry_over_stories == 1
    assert metrics.sprints[1].carry_over_stories == 1  # la rechazada no se completó
    assert metrics.velocity.average == 6.5
    assert metrics.velocity.say_do_percent == 65
    assert metrics.velocity.suggested_capacity == 6
    assert metrics.quality.acceptance_percent == 50
    assert metrics.quality.carry_over_percent == 50
    assert metrics.flow.avg_throughput == 1.0


def test_suggested_capacity_defaults_without_history():
    metrics = compute_scrum_metrics(data([], []))
    assert metrics.velocity.suggested_capacity == 20
    assert metrics.active is None


def test_active_sprint_burndown_wip_trend_and_aging():
    s = sprint(1, ACTIVE, 10, 23)
    a = item(s, 5, DONE, started_at=at(10), done_at=at(12))
    b = item(s, 3, REVIEW, started_at=at(11))
    c = item(s, 2, TODO)
    events = [
        SprintItemEvent(uuid.uuid4(), a.id, TODO, IN_PROGRESS, None, at(10)),
        SprintItemEvent(uuid.uuid4(), a.id, IN_PROGRESS, DONE, None, at(12)),
        SprintItemEvent(uuid.uuid4(), b.id, TODO, IN_PROGRESS, None, at(11)),
        SprintItemEvent(uuid.uuid4(), b.id, IN_PROGRESS, REVIEW, None, at(13)),
    ]
    metrics = compute_scrum_metrics(data([s], [a, b, c], today=date(2026, 11, 16), events=events))
    active = metrics.active

    assert active.total_points == 10 and active.done_points == 5
    assert active.progress_percent == 50
    assert [p.value for p in active.burndown] == [10, 10, 5, 5, 5, 5, 5]
    assert [p.value for p in active.wip_trend] == [1, 2, 1, 1, 1, 1, 1]
    assert [x.story_id for x in active.aging] == [b.story_id]
    assert active.status_counts == {TODO: 1, IN_PROGRESS: 0, REVIEW: 1, DONE: 1}
    assert metrics.flow.wip == 1
    assert not active.overdue


def test_team_mood_health_members_and_defects():
    s1 = sprint(1, CLOSED, 1, 7)
    s2 = sprint(2, ACTIVE, 8, 21)
    mine = item(s2, 3, IN_PROGRESS, started_at=at(9))
    done = item(s2, 5, DONE, started_at=at(8), done_at=at(10))
    d1 = Ceremony(uuid.uuid4(), s1.id, DAILY, date(2026, 11, 2))
    d2 = Ceremony(uuid.uuid4(), s2.id, DAILY, date(2026, 11, 9))
    r1 = Ceremony(uuid.uuid4(), s1.id, RETRO, date(2026, 11, 7))
    entries = [
        DailyEntry(uuid.uuid4(), d1.id, ALICE, None, None, None, 2),
        DailyEntry(uuid.uuid4(), d2.id, ALICE, "x", "y", "Sin acceso a staging", 4),
        DailyEntry(uuid.uuid4(), d2.id, BOB, None, None, "  ", 5),
    ]
    scores = [
        HealthScore(uuid.uuid4(), r1.id, ALICE, "motivacion", 3),
        HealthScore(uuid.uuid4(), r1.id, BOB, "motivacion", 4),
    ]
    defects = [
        Defect(uuid.uuid4(), s2.id, None, "Error login", "alta", escaped=True),
        Defect(uuid.uuid4(), s2.id, None, "Typo", "baja", resolved_at=at(10)),
    ]
    metrics = compute_scrum_metrics(
        data(
            [s1, s2],
            [mine, done],
            ceremonies=[d1, d2, r1],
            daily_entries=entries,
            health_scores=scores,
            defects=defects,
            assignees={mine.story_id: ALICE, done.story_id: ALICE},
            member_ids=[ALICE, BOB],
        )
    )

    assert metrics.team.avg_mood == 4.5
    assert metrics.team.previous_mood == 2
    motivation = next(h for h in metrics.team.health if h.dimension == "motivacion")
    assert motivation.current == 3.5 and motivation.previous is None
    assert [b.text for b in metrics.active.blockers] == ["Sin acceso a staging"]

    alice, bob = metrics.members
    assert (alice.assigned_stories, alice.wip, alice.completed_points) == (2, 1, 5)
    assert (alice.blockers, alice.avg_mood, alice.dailies) == (1, 4, 1)
    assert (bob.assigned_stories, bob.blockers, bob.avg_mood) == (0, 0, 5)

    assert metrics.quality.defects == 2
    assert metrics.quality.escaped_defects == 1
    assert metrics.quality.open_defects == 1
