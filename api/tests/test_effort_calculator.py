from src.domain.services.effort_calculator import calculate_effort


def _ia(complejidad, datos, experimentacion, validacion, incertidumbre):
    return {
        "complejidad_tecnica": complejidad,
        "datos": datos,
        "experimentacion": experimentacion,
        "validacion": validacion,
        "incertidumbre": incertidumbre,
    }


def test_minimum_values_give_one_story_point():
    result = calculate_effort(_ia(1, 1, 1, 1, 1), "IA")
    assert result.effort == 4
    assert result.story_points == 1
    assert not result.needs_spike


def test_uncertainty_multiplies_the_base_instead_of_adding():
    low = calculate_effort(_ia(3, 3, 3, 3, 1), "IA")
    high = calculate_effort(_ia(3, 3, 3, 3, 4), "IA")
    assert low.effort == 12
    assert high.effort == 17.4  # 12 * 1.45
    assert (low.story_points, high.story_points) == (3, 8)


def test_missing_factor_gives_no_score():
    result = calculate_effort(_ia(3, None, 3, 3, 3), "IA")
    assert result.effort is None
    assert result.story_points is None
    assert not result.needs_spike


def test_max_experimentation_or_uncertainty_needs_spike():
    for values in (_ia(2, 2, 5, 2, 2), _ia(2, 2, 2, 2, 5)):
        result = calculate_effort(values, "IA")
        assert result.needs_spike
        assert result.effort is not None
        assert result.story_points is None


def test_score_above_last_band_needs_spike():
    result = calculate_effort(_ia(4, 4, 4, 4, 4), "IA")  # 16 * 1.45 = 23.2 → 13 SP
    assert result.story_points == 13
    result = calculate_effort(_ia(5, 5, 4, 5, 4), "IA")  # 19 * 1.45 = 27.55
    assert result.needs_spike


def test_traditional_story_uses_its_own_factors():
    values = {
        "complejidad_tecnica": 2,
        "integraciones": 2,
        "ui_ux": 3,
        "pruebas": 2,
        "incertidumbre": 1,
    }
    assert calculate_effort(values, "Tradicional").story_points == 2
    # Los factores de IA no completan una HU tradicional.
    assert calculate_effort(_ia(2, 2, 2, 2, 1), "Tradicional").effort is None
