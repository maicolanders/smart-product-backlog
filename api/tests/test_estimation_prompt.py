import json

import pytest

from src.domain.exceptions import ExternalServiceException
from src.infrastructure.ai.estimation_prompt import parse_estimation_response


def _response(*estimations):
    return "```json\n" + json.dumps({"estimations": list(estimations)}) + "\n```"


def test_parses_factors_questions_and_confidence():
    raw = _response(
        {
            "id": "s1",
            "factors": {
                "complejidad_tecnica": {"value": 4, "justification": "Varios modelos"},
                "datos": {"value": None, "justification": "No se sabe"},
                "experimentacion": {"value": 3},
                "validacion": {"value": 2},
                "incertidumbre": {"value": 5},
            },
            "questions": ["¿Existen datos históricos etiquetados?", " "],
            "confidence": "Media",
        }
    )
    [result] = parse_estimation_response(raw, {"s1": "IA"})

    values = {f.key: f.value for f in result.factors}
    assert values == {
        "complejidad_tecnica": 4,
        "datos": None,
        "experimentacion": 3,
        "validacion": 2,
        "incertidumbre": 5,
    }
    assert result.factors[0].justification == "Varios modelos"
    assert result.questions == ["¿Existen datos históricos etiquetados?"]
    assert result.confidence == "media"


def test_out_of_range_or_unknown_factors_become_none():
    raw = _response(
        {
            "id": "s1",
            "factors": {
                "complejidad_tecnica": {"value": 9},
                "integraciones": {"value": "alto"},
                "ui_ux": {"value": True},
                "datos": {"value": 2},
            },
            "confidence": "segura",
        }
    )
    [result] = parse_estimation_response(raw, {"s1": "Tradicional"})

    assert [f.key for f in result.factors] == [
        "complejidad_tecnica",
        "integraciones",
        "ui_ux",
        "pruebas",
        "incertidumbre",
    ]
    assert all(f.value is None for f in result.factors)
    assert result.confidence is None


def test_ignores_unknown_story_ids():
    raw = _response({"id": "otra", "factors": {}}, {"id": "s1", "factors": {}})
    results = parse_estimation_response(raw, {"s1": "IA"})
    assert [r.story_id for r in results] == ["s1"]


@pytest.mark.parametrize("raw", ["no es json", '{"otra": []}', _response({"id": "x"})])
def test_invalid_responses_raise(raw):
    with pytest.raises(ExternalServiceException):
        parse_estimation_response(raw, {"s1": "IA"})
