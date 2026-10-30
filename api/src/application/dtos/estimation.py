from typing import Annotated

from pydantic import BaseModel, Field

FactorValue = Annotated[int, Field(ge=1, le=5)] | None
Answer = Annotated[str, Field(max_length=2000)] | None


class EstimationFactorDTO(BaseModel):
    key: str
    value: int | None
    justification: str | None


class EstimationQuestionDTO(BaseModel):
    question: str
    answer: str | None


class EstimationDTO(BaseModel):
    factors: list[EstimationFactorDTO]
    questions: list[EstimationQuestionDTO]
    confidence: str | None
    effort: float | None
    story_points: int | None
    needs_spike: bool
    adjusted_by_user: bool


class EstimationStoryResponseDTO(BaseModel):
    id: str
    epic_id: str
    epic_title: str
    role: str | None
    need: str | None
    benefit: str | None
    acceptance_criteria: list[str]
    story_type: str | None
    status: str
    estimation: EstimationDTO | None


class FactorRubricDTO(BaseModel):
    key: str
    label: str
    low: str
    mid: str
    high: str


class StoryPointBandDTO(BaseModel):
    max_effort: float
    story_points: int


class EstimationReferenceDTO(BaseModel):
    """Rúbrica y calibración vigentes, para explicar cada cálculo en la UI."""

    rubrics: dict[str, list[FactorRubricDTO]]
    uncertainty_factor: str
    uncertainty_step: float
    spike_factors: list[str]
    max_value: int
    bands: list[StoryPointBandDTO]


class EstimationReviewResponseDTO(BaseModel):
    stories: list[EstimationStoryResponseDTO]
    reference: EstimationReferenceDTO


class UpdateStoryEstimationRequestDTO(BaseModel):
    # Solo se cambian los factores enviados; null deja el factor sin valorar.
    factors: dict[str, FactorValue] = Field(default_factory=dict, max_length=10)
    answers: list[Answer] | None = Field(default=None, max_length=30)


class AnswerEstimationQuestionsRequestDTO(BaseModel):
    answers: list[Answer] = Field(min_length=1, max_length=30)
