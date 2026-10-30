"""Conversión de factores y preguntas previas a/desde las columnas JSONB."""

from typing import Any

from src.domain.models.estimation import EstimationFactor, EstimationQuestion


def factors_to_json(factors: list[EstimationFactor]) -> list[dict[str, Any]]:
    return [{"key": f.key, "value": f.value, "justification": f.justification} for f in factors]


def factors_from_json(data: list[dict[str, Any]]) -> list[EstimationFactor]:
    return [
        EstimationFactor(key=f["key"], value=f.get("value"), justification=f.get("justification"))
        for f in data
    ]


def questions_to_json(questions: list[EstimationQuestion]) -> list[dict[str, Any]]:
    return [{"question": q.question, "answer": q.answer} for q in questions]


def questions_from_json(data: list[dict[str, Any]]) -> list[EstimationQuestion]:
    return [EstimationQuestion(question=q["question"], answer=q.get("answer")) for q in data]
