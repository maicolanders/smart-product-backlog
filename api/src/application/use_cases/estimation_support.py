"""Piezas compartidas por los casos de uso de la etapa 3 (estimación)."""

from uuid import UUID, uuid4

from src.domain.exceptions import BusinessRuleViolationException, EntityNotFoundException
from src.domain.models.epic import Epic
from src.domain.models.estimation import Estimation, EstimationFactor, EstimationQuestion
from src.domain.models.project import Project
from src.domain.models.user_story import UserStory
from src.domain.repositories.agent_config_repository import (
    AgentConfigRepositoryInterface,
)
from src.domain.repositories.epic_repository import EpicRepositoryInterface
from src.domain.repositories.user_story_repository import UserStoryRepositoryInterface
from src.domain.services.agent_client import AgentCallParams
from src.domain.services.effort_calculator import calculate_effort
from src.domain.services.encryption import EncryptionServiceInterface


async def get_project_story(
    project_id: UUID,
    story_id: UUID,
    user_story_repository: UserStoryRepositoryInterface,
    epic_repository: EpicRepositoryInterface,
) -> tuple[Epic, UserStory]:
    story = await user_story_repository.get_by_id(str(story_id))
    epic = await epic_repository.get_by_id(str(story.epic_id)) if story else None
    if not story or not epic or epic.project_id != project_id:
        raise EntityNotFoundException(f"Historia {story_id} no encontrada en este proyecto")
    return epic, story


async def resolve_agent_params(
    user_id: UUID,
    agent_config_repository: AgentConfigRepositoryInterface,
    encryption_service: EncryptionServiceInterface,
) -> AgentCallParams:
    configs = await agent_config_repository.list_by_user(str(user_id))
    config = next((c for c in configs if c.is_active), None)
    if not config:
        raise BusinessRuleViolationException(
            "No tienes ningún agente de IA configurado. Configura uno en "
            "Configuración → Agentes de IA antes de estimar."
        )
    return AgentCallParams(
        provider=config.provider,
        model_name=config.model_name,
        api_key=(
            encryption_service.decrypt(config.api_key_encrypted)
            if config.api_key_encrypted
            else None
        ),
        base_url=config.base_url,
    )


def project_context(project: Project) -> str:
    return f"{project.name}: {project.description or 'sin descripción'}"


def build_estimation(
    story_id: UUID,
    story_type: str | None,
    factors: list[EstimationFactor],
    questions: list[EstimationQuestion],
    confidence: str | None,
    adjusted_by_user: bool,
) -> Estimation:
    """El backend, no el LLM, calcula el puntaje y los Story Points."""
    result = calculate_effort({f.key: f.value for f in factors}, story_type)
    return Estimation(
        id=uuid4(),
        story_id=story_id,
        factors=factors,
        questions=questions,
        confidence=confidence,
        effort=result.effort,
        story_points=result.story_points,
        needs_spike=result.needs_spike,
        adjusted_by_user=adjusted_by_user,
    )
