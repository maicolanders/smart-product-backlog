from typing import Literal

from pydantic import BaseModel, Field

from src.application.dtos.estimation import (
    Answer,
    EstimationFactorDTO,
    EstimationQuestionDTO,
    FactorRubricDTO,
    FactorValue,
)

Method = Literal["WSJF", "valor_esfuerzo", "MoSCoW"]
Moscow = Literal["Must", "Should", "Could", "Won't"]


class PrioritizationDTO(BaseModel):
    method: str
    factors: list[EstimationFactorDTO]
    moscow: str | None
    moscow_justification: str | None
    questions: list[EstimationQuestionDTO]
    confidence: str | None
    score: float | None
    priority: int | None
    adjusted_by_user: bool


class PrioritizationStoryResponseDTO(BaseModel):
    id: str
    epic_id: str
    epic_title: str
    role: str | None
    need: str | None
    benefit: str | None
    acceptance_criteria: list[str]
    story_type: str | None
    status: str
    # Tamaño usado como esfuerzo: SP de la etapa 3, o la banda de su puntaje si es spike.
    story_points: int | None
    needs_spike: bool
    job_size: int | None
    prioritization: PrioritizationDTO | None


class PrioritizationMethodDTO(BaseModel):
    key: str
    label: str
    formula: str
    description: str


class MoscowCategoryDTO(BaseModel):
    key: str
    label: str
    description: str


class PrioritizationReferenceDTO(BaseModel):
    """Métodos, rúbrica de valor y categorías vigentes, para explicar cada
    cálculo en la UI."""

    methods: list[PrioritizationMethodDTO]
    value_rubric: list[FactorRubricDTO]
    business_value_factor: str
    moscow_categories: list[MoscowCategoryDTO]


class PrioritizationReviewResponseDTO(BaseModel):
    method: str
    stories: list[PrioritizationStoryResponseDTO]
    reference: PrioritizationReferenceDTO


class SetPrioritizationMethodRequestDTO(BaseModel):
    method: Method


class UpdateStoryPrioritizationRequestDTO(BaseModel):
    # Solo se cambian los campos enviados; null deja el factor sin valorar.
    factors: dict[str, FactorValue] = Field(default_factory=dict, max_length=10)
    moscow: Moscow | None = None
    answers: list[Answer] | None = Field(default=None, max_length=30)


class MoveStoryPriorityRequestDTO(BaseModel):
    direction: Literal["up", "down"]
