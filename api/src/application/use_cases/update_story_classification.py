from uuid import UUID, uuid4

from src.domain.exceptions import BusinessRuleViolationException, EntityNotFoundException
from src.domain.models.classification import Classification
from src.domain.models.user_story import TYPE_IA, UserStory
from src.domain.repositories.agent_config_repository import (
    AgentConfigRepositoryInterface,
)
from src.domain.repositories.classification_repository import (
    ClassificationRepositoryInterface,
)
from src.domain.repositories.project_member_repository import (
    ProjectMemberRepositoryInterface,
)
from src.domain.repositories.user_story_repository import UserStoryRepositoryInterface


class UpdateStoryClassificationUseCase:
    def __init__(
        self,
        user_story_repository: UserStoryRepositoryInterface,
        classification_repository: ClassificationRepositoryInterface,
        project_member_repository: ProjectMemberRepositoryInterface,
        agent_config_repository: AgentConfigRepositoryInterface,
    ):
        self.user_story_repository = user_story_repository
        self.classification_repository = classification_repository
        self.project_member_repository = project_member_repository
        self.agent_config_repository = agent_config_repository

    async def execute(
        self,
        project_id: UUID,
        user_id: UUID,
        story_id: UUID,
        story_type: str,
        justification: str | None,
        assignee_id: UUID | None,
        agent_config_id: UUID | None,
    ) -> UserStory:
        story = await self.user_story_repository.get_by_id(str(story_id))
        if not story:
            raise EntityNotFoundException(f"Historia {story_id} no encontrada")

        # El responsable depende del tipo: una HU IA la atiende un agente y
        # una Tradicional, un miembro del proyecto. Nunca ambos.
        if story_type == TYPE_IA:
            story.agent_config_id = await self._resolve_agent(
                user_id, agent_config_id, story.agent_config_id
            )
            story.assignee_id = None
        else:
            if assignee_id and not await self.project_member_repository.get_by_project_and_user(
                str(project_id), str(assignee_id)
            ):
                raise BusinessRuleViolationException(
                    "El responsable debe ser un miembro de este proyecto."
                )
            story.assignee_id = assignee_id
            story.agent_config_id = None

        story.story_type = story_type
        updated = await self.user_story_repository.update(story)

        await self.classification_repository.upsert(
            Classification(
                id=uuid4(), story_id=story_id, type=story_type, justification=justification
            )
        )
        return updated

    async def _resolve_agent(
        self, user_id: UUID, requested_id: UUID | None, current_id: UUID | None
    ) -> UUID | None:
        """Agente elegido si es válido; si no se elige ninguno, se conserva el
        que ya tenía la HU o, por defecto, el primer agente activo del usuario."""
        if requested_id and requested_id == current_id:
            return current_id

        configs = await self.agent_config_repository.list_by_user(str(user_id))
        active_ids = [config.id for config in configs if config.is_active]
        if requested_id:
            if requested_id not in active_ids:
                raise BusinessRuleViolationException(
                    "El agente seleccionado no existe o no está activo en tu cuenta."
                )
            return requested_id
        return current_id or (active_ids[0] if active_ids else None)
