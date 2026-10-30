from src.domain.services.effort_calculator import job_size
from src.domain.services.priority_calculator import (
    PriorityInput,
    priority_score,
    rank_stories,
)


def _item(story_id, valor, urgencia, riesgo, moscow, size):
    return PriorityInput(
        story_id=story_id,
        values={"valor_negocio": valor, "urgencia": urgencia, "reduccion_riesgo": riesgo},
        moscow=moscow,
        job_size=size,
    )


def test_wsjf_divides_all_value_factors_by_size():
    assert priority_score("WSJF", _item("a", 5, 4, 3, "Must", 3)) == 4.0
    assert priority_score("WSJF", _item("a", 5, None, 3, "Must", 3)) is None


def test_value_effort_uses_only_business_value():
    assert priority_score("valor_esfuerzo", _item("a", 4, None, None, None, 8)) == 0.5


def test_missing_size_gives_no_score():
    assert priority_score("WSJF", _item("a", 5, 5, 5, "Must", None)) is None


def test_moscow_orders_by_category_then_value_per_point():
    items = [
        _item("could-quick", 5, 1, 1, "Could", 1),
        _item("must-big", 3, 1, 1, "Must", 8),
        _item("must-quick", 3, 1, 1, "Must", 1),
        _item("sin-categoria", 5, 5, 5, None, 1),
    ]
    order = [story_id for story_id, _ in rank_stories("MoSCoW", items)]
    assert order == ["must-quick", "must-big", "could-quick", "sin-categoria"]


def test_incomplete_stories_go_last_in_received_order():
    items = [
        _item("incompleta-1", None, 1, 1, "Must", 2),
        _item("baja", 1, 1, 1, "Must", 8),
        _item("incompleta-2", 5, 5, 5, "Must", None),
        _item("alta", 5, 5, 5, "Must", 1),
    ]
    order = [story_id for story_id, _ in rank_stories("WSJF", items)]
    assert order == ["alta", "baja", "incompleta-1", "incompleta-2"]


def test_spike_job_size_uses_band_from_effort():
    assert job_size(effort=17.4, story_points=None) == 8
    assert job_size(effort=30, story_points=None) == 21
    assert job_size(effort=11.5, story_points=3) == 3
    assert job_size(effort=None, story_points=None) is None
