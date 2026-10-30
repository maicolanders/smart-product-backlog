from uuid import UUID

from fastapi import APIRouter, Depends

from src.application.dtos.estimation import (
    AnswerEstimationQuestionsRequestDTO,
    EstimationDTO,
    EstimationFactorDTO,
    EstimationQuestionDTO,
    EstimationReferenceDTO,
    EstimationReviewResponseDTO,
    EstimationStoryResponseDTO,
    FactorRubricDTO,
    StoryPointBandDTO,
    UpdateStoryEstimationRequestDTO,
)
from src.application.use_cases.answer_estimation_questions import (
    AnswerEstimationQuestionsUseCase,
)
from src.application.use_cases.estimate_project_stories import (
    EstimateProjectStoriesUseCase,
)
from src.application.use_cases.get_estimation_review import GetEstimationReviewUseCase
from src.application.use_cases.update_story_estimation import (
    UpdateStoryEstimationUseCase,
)
from src.domain.models.epic import Epic
from src.domain.models.estimation import Estimation
from src.domain.models.user import User
from src.domain.models.user_story import TYPE_IA, TYPE_TRADICIONAL, UserStory
from src.domain.services.effort_calculator import (
    FIBONACCI_BANDS,
    MAX_VALUE,
    SPIKE_FACTORS,
    UNCERTAINTY,
    UNCERTAINTY_STEP,
)
from src.domain.services.estimation_rubric import FactorRubric, rubric_for
from src.presentation.api.v1.errors import HANDLED_EXCEPTIONS, to_http_exception
from src.presentation.dependencies import (
    get_answer_estimation_questions_use_case,
    get_current_user,
    get_estimate_project_stories_use_case,
    get_get_estimation_review_use_case,
    get_update_story_estimation_use_case,
)

router = APIRouter(prefix="/projects", tags=["Estimation"])


def to_estimation_dto(estimation: Estimation) -> EstimationDTO:
    return EstimationDTO(
        factors=[
            EstimationFactorDTO(key=f.key, value=f.value, justification=f.justification)
            for f in estimation.factors
        ],
        questions=[
            EstimationQuestionDTO(question=q.question, answer=q.answer)
            for q in estimation.questions
        ],
        confidence=estimation.confidence,
        effort=estimation.effort,
        story_points=estimation.story_points,
        needs_spike=estimation.needs_spike,
        adjusted_by_user=estimation.adjusted_by_user,
    )


def to_rubric_dto(rubric: tuple[FactorRubric, ...]) -> list[FactorRubricDTO]:
    return [
        FactorRubricDTO(key=f.key, label=f.label, low=f.low, mid=f.mid, high=f.high)
        for f in rubric
    ]


_REFERENCE = EstimationReferenceDTO(
    rubrics={
        story_type: to_rubric_dto(rubric_for(story_type))
        for story_type in (TYPE_IA, TYPE_TRADICIONAL)
    },
    uncertainty_factor=UNCERTAINTY,
    uncertainty_step=UNCERTAINTY_STEP,
    spike_factors=list(SPIKE_FACTORS),
    max_value=MAX_VALUE,
    bands=[
        StoryPointBandDTO(max_effort=limit, story_points=sp) for limit, sp in FIBONACCI_BANDS
    ],
)


def _to_review_response(
    rows: list[tuple[Epic, UserStory, Estimation | None]]
) -> EstimationReviewResponseDTO:
    return EstimationReviewResponseDTO(
        stories=[
            EstimationStoryResponseDTO(
                id=str(story.id),
                epic_id=str(epic.id),
                epic_title=epic.title,
                role=story.role,
                need=story.need,
                benefit=story.benefit,
                acceptance_criteria=story.acceptance_criteria,
                story_type=story.story_type,
                status=story.status,
                estimation=to_estimation_dto(estimation) if estimation else None,
            )
            for epic, story, estimation in rows
        ],
        reference=_REFERENCE,
    )


@router.post("/{project_id}/estimate", response_model=EstimationReviewResponseDTO)
async def estimate_project_stories(
    project_id: UUID,
    current_user: User = Depends(get_current_user),
    estimate_use_case: EstimateProjectStoriesUseCase = Depends(
        get_estimate_project_stories_use_case
    ),
    review_use_case: GetEstimationReviewUseCase = Depends(
        get_get_estimation_review_use_case
    ),
):
    try:
        await estimate_use_case.execute(project_id, current_user.id)
    except HANDLED_EXCEPTIONS as exc:
        raise to_http_exception(exc) from exc

    return _to_review_response(await review_use_case.execute(project_id))


@router.get("/{project_id}/estimation", response_model=EstimationReviewResponseDTO)
async def get_estimation_review(
    project_id: UUID,
    current_user: User = Depends(get_current_user),
    use_case: GetEstimationReviewUseCase = Depends(get_get_estimation_review_use_case),
):
    try:
        rows = await use_case.execute(project_id)
    except HANDLED_EXCEPTIONS as exc:
        raise to_http_exception(exc) from exc

    return _to_review_response(rows)


@router.patch("/{project_id}/stories/{story_id}/estimation", response_model=EstimationDTO)
async def update_story_estimation(
    project_id: UUID,
    story_id: UUID,
    payload: UpdateStoryEstimationRequestDTO,
    current_user: User = Depends(get_current_user),
    use_case: UpdateStoryEstimationUseCase = Depends(get_update_story_estimation_use_case),
):
    try:
        estimation = await use_case.execute(
            project_id, story_id, payload.factors, payload.answers
        )
    except HANDLED_EXCEPTIONS as exc:
        raise to_http_exception(exc) from exc

    return to_estimation_dto(estimation)


@router.post("/{project_id}/stories/{story_id}/reestimate", response_model=EstimationDTO)
async def answer_estimation_questions(
    project_id: UUID,
    story_id: UUID,
    payload: AnswerEstimationQuestionsRequestDTO,
    current_user: User = Depends(get_current_user),
    use_case: AnswerEstimationQuestionsUseCase = Depends(
        get_answer_estimation_questions_use_case
    ),
):
    try:
        estimation = await use_case.execute(
            project_id, current_user.id, story_id, payload.answers
        )
    except HANDLED_EXCEPTIONS as exc:
        raise to_http_exception(exc) from exc

    return to_estimation_dto(estimation)
