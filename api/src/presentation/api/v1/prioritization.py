from uuid import UUID

from fastapi import APIRouter, Depends

from src.application.dtos.estimation import (
    AnswerEstimationQuestionsRequestDTO,
    EstimationFactorDTO,
    EstimationQuestionDTO,
)
from src.application.dtos.prioritization import (
    MoscowCategoryDTO,
    MoveStoryPriorityRequestDTO,
    PrioritizationDTO,
    PrioritizationMethodDTO,
    PrioritizationReferenceDTO,
    PrioritizationReviewResponseDTO,
    PrioritizationStoryResponseDTO,
    SetPrioritizationMethodRequestDTO,
    UpdateStoryPrioritizationRequestDTO,
)
from src.application.use_cases.answer_prioritization_questions import (
    AnswerPrioritizationQuestionsUseCase,
)
from src.application.use_cases.get_prioritization_review import (
    GetPrioritizationReviewUseCase,
    ReviewRow,
)
from src.application.use_cases.move_story_priority import MoveStoryPriorityUseCase
from src.application.use_cases.prioritize_project_stories import (
    PrioritizeProjectStoriesUseCase,
)
from src.application.use_cases.set_prioritization_method import (
    SetPrioritizationMethodUseCase,
)
from src.application.use_cases.update_story_prioritization import (
    UpdateStoryPrioritizationUseCase,
)
from src.domain.models.prioritization import Prioritization
from src.domain.models.user import User
from src.domain.services.effort_calculator import job_size
from src.domain.services.prioritization_rubric import (
    BUSINESS_VALUE,
    MOSCOW_CATEGORIES,
    PRIORITIZATION_METHODS,
    VALUE_RUBRIC,
)
from src.presentation.api.v1.errors import HANDLED_EXCEPTIONS, to_http_exception
from src.presentation.api.v1.estimation import to_rubric_dto
from src.presentation.dependencies import (
    get_answer_prioritization_questions_use_case,
    get_current_user,
    get_get_prioritization_review_use_case,
    get_move_story_priority_use_case,
    get_prioritize_project_stories_use_case,
    get_set_prioritization_method_use_case,
    get_update_story_prioritization_use_case,
)

router = APIRouter(prefix="/projects", tags=["Prioritization"])

_REFERENCE = PrioritizationReferenceDTO(
    methods=[
        PrioritizationMethodDTO(
            key=m.key, label=m.label, formula=m.formula, description=m.description
        )
        for m in PRIORITIZATION_METHODS
    ],
    value_rubric=to_rubric_dto(VALUE_RUBRIC),
    business_value_factor=BUSINESS_VALUE,
    moscow_categories=[
        MoscowCategoryDTO(key=c.key, label=c.label, description=c.description)
        for c in MOSCOW_CATEGORIES
    ],
)


def _to_prioritization_dto(prioritization: Prioritization) -> PrioritizationDTO:
    return PrioritizationDTO(
        method=prioritization.method,
        factors=[
            EstimationFactorDTO(key=f.key, value=f.value, justification=f.justification)
            for f in prioritization.factors
        ],
        moscow=prioritization.moscow,
        moscow_justification=prioritization.moscow_justification,
        questions=[
            EstimationQuestionDTO(question=q.question, answer=q.answer)
            for q in prioritization.questions
        ],
        confidence=prioritization.confidence,
        score=prioritization.score,
        priority=prioritization.priority,
        adjusted_by_user=prioritization.adjusted_by_user,
    )


def _to_review_response(method: str, rows: list[ReviewRow]) -> PrioritizationReviewResponseDTO:
    return PrioritizationReviewResponseDTO(
        method=method,
        stories=[
            PrioritizationStoryResponseDTO(
                id=str(story.id),
                epic_id=str(epic.id),
                epic_title=epic.title,
                role=story.role,
                need=story.need,
                benefit=story.benefit,
                acceptance_criteria=story.acceptance_criteria,
                story_type=story.story_type,
                status=story.status,
                story_points=estimation.story_points if estimation else None,
                needs_spike=estimation.needs_spike if estimation else False,
                job_size=(
                    job_size(estimation.effort, estimation.story_points) if estimation else None
                ),
                prioritization=(
                    _to_prioritization_dto(prioritization) if prioritization else None
                ),
            )
            for epic, story, estimation, prioritization in rows
        ],
        reference=_REFERENCE,
    )


async def _review(
    project_id: UUID, use_case: GetPrioritizationReviewUseCase
) -> PrioritizationReviewResponseDTO:
    method, rows = await use_case.execute(project_id)
    return _to_review_response(method, rows)


# Cada cambio puede mover varias HU de posición, por eso todos los endpoints
# devuelven la revisión completa en el nuevo orden.


@router.post("/{project_id}/prioritize", response_model=PrioritizationReviewResponseDTO)
async def prioritize_project_stories(
    project_id: UUID,
    current_user: User = Depends(get_current_user),
    use_case: PrioritizeProjectStoriesUseCase = Depends(get_prioritize_project_stories_use_case),
    review_use_case: GetPrioritizationReviewUseCase = Depends(
        get_get_prioritization_review_use_case
    ),
):
    try:
        await use_case.execute(project_id, current_user.id)
    except HANDLED_EXCEPTIONS as exc:
        raise to_http_exception(exc) from exc
    return await _review(project_id, review_use_case)


@router.get("/{project_id}/prioritization", response_model=PrioritizationReviewResponseDTO)
async def get_prioritization_review(
    project_id: UUID,
    current_user: User = Depends(get_current_user),
    review_use_case: GetPrioritizationReviewUseCase = Depends(
        get_get_prioritization_review_use_case
    ),
):
    try:
        return await _review(project_id, review_use_case)
    except HANDLED_EXCEPTIONS as exc:
        raise to_http_exception(exc) from exc


@router.put(
    "/{project_id}/prioritization/method", response_model=PrioritizationReviewResponseDTO
)
async def set_prioritization_method(
    project_id: UUID,
    payload: SetPrioritizationMethodRequestDTO,
    current_user: User = Depends(get_current_user),
    use_case: SetPrioritizationMethodUseCase = Depends(get_set_prioritization_method_use_case),
    review_use_case: GetPrioritizationReviewUseCase = Depends(
        get_get_prioritization_review_use_case
    ),
):
    try:
        await use_case.execute(project_id, payload.method)
    except HANDLED_EXCEPTIONS as exc:
        raise to_http_exception(exc) from exc
    return await _review(project_id, review_use_case)


@router.patch(
    "/{project_id}/stories/{story_id}/prioritization",
    response_model=PrioritizationReviewResponseDTO,
)
async def update_story_prioritization(
    project_id: UUID,
    story_id: UUID,
    payload: UpdateStoryPrioritizationRequestDTO,
    current_user: User = Depends(get_current_user),
    use_case: UpdateStoryPrioritizationUseCase = Depends(
        get_update_story_prioritization_use_case
    ),
    review_use_case: GetPrioritizationReviewUseCase = Depends(
        get_get_prioritization_review_use_case
    ),
):
    try:
        await use_case.execute(
            project_id,
            story_id,
            payload.factors,
            payload.moscow,
            "moscow" in payload.model_fields_set,
            payload.answers,
        )
    except HANDLED_EXCEPTIONS as exc:
        raise to_http_exception(exc) from exc
    return await _review(project_id, review_use_case)


@router.post(
    "/{project_id}/stories/{story_id}/reprioritize",
    response_model=PrioritizationReviewResponseDTO,
)
async def answer_prioritization_questions(
    project_id: UUID,
    story_id: UUID,
    payload: AnswerEstimationQuestionsRequestDTO,
    current_user: User = Depends(get_current_user),
    use_case: AnswerPrioritizationQuestionsUseCase = Depends(
        get_answer_prioritization_questions_use_case
    ),
    review_use_case: GetPrioritizationReviewUseCase = Depends(
        get_get_prioritization_review_use_case
    ),
):
    try:
        await use_case.execute(project_id, current_user.id, story_id, payload.answers)
    except HANDLED_EXCEPTIONS as exc:
        raise to_http_exception(exc) from exc
    return await _review(project_id, review_use_case)


@router.post(
    "/{project_id}/stories/{story_id}/priority/move",
    response_model=PrioritizationReviewResponseDTO,
)
async def move_story_priority(
    project_id: UUID,
    story_id: UUID,
    payload: MoveStoryPriorityRequestDTO,
    current_user: User = Depends(get_current_user),
    use_case: MoveStoryPriorityUseCase = Depends(get_move_story_priority_use_case),
    review_use_case: GetPrioritizationReviewUseCase = Depends(
        get_get_prioritization_review_use_case
    ),
):
    try:
        await use_case.execute(project_id, story_id, payload.direction)
    except HANDLED_EXCEPTIONS as exc:
        raise to_http_exception(exc) from exc
    return await _review(project_id, review_use_case)
