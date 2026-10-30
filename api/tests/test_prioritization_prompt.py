import json

from src.infrastructure.ai.prioritization_prompt import parse_prioritization_response


def test_parses_factors_and_normalizes_moscow():
    raw = json.dumps(
        {
            "prioritizations": [
                {
                    "id": "s1",
                    "factors": {
                        "valor_negocio": {"value": 5, "justification": "Núcleo"},
                        "urgencia": {"value": None},
                        "reduccion_riesgo": {"value": 2},
                    },
                    "moscow": "won’t",
                    "questions": ["¿Hay fecha límite?"],
                    "confidence": "alta",
                },
                {"id": "s2", "factors": {}, "moscow": "tal vez"},
                {"id": "desconocida", "factors": {}},
            ]
        }
    )
    results = parse_prioritization_response(raw, {"s1", "s2"})

    assert [r.story_id for r in results] == ["s1", "s2"]
    first, second = results
    assert {f.key: f.value for f in first.factors} == {
        "valor_negocio": 5,
        "urgencia": None,
        "reduccion_riesgo": 2,
    }
    assert first.moscow == "Won't"
    assert first.questions == ["¿Hay fecha límite?"]
    assert second.moscow is None
