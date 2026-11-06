from datetime import datetime, timezone
from uuid import UUID, uuid4

from src.application.use_cases.estimation_support import project_context, resolve_agent_params
from src.application.use_cases.get_final_backlog import GetFinalBacklogUseCase
from src.domain.exceptions import EntityNotFoundException
from src.domain.models.technical_spec import StorySpec, TechnicalSpec
from src.domain.repositories.agent_config_repository import (
    AgentConfigRepositoryInterface,
)
from src.domain.repositories.technical_spec_repository import (
    TechnicalSpecRepositoryInterface,
)
from src.domain.services.agent_client import (
    AgentClientFactoryInterface,
    EpicToSpecify,
    StoryToSpecify,
)
from src.domain.services.backlog_consolidator import EpicBacklog
from src.domain.services.encryption import EncryptionServiceInterface


def _to_epic_to_specify(group: EpicBacklog) -> EpicToSpecify:
    return EpicToSpecify(
        title=group.epic.title,
        description=group.epic.description,
        stories=[
            StoryToSpecify(
                id=str(item.story.id),
                story_type=item.story.story_type,
                role=item.story.role,
                need=item.story.need,
                benefit=item.story.benefit,
                acceptance_criteria=item.story.acceptance_criteria,
                story_points=item.estimation.story_points if item.estimation else None,
            )
            for item in group.items
        ],
    )


class GenerateTechnicalSpecUseCase:
    """Genera (o regenera) con IA la spec técnica de las épicas del backlog
    final: todas, o solo `epic_id`. Una llamada al agente por épica."""

    def __init__(
        self,
        get_final_backlog: GetFinalBacklogUseCase,
        agent_config_repository: AgentConfigRepositoryInterface,
        encryption_service: EncryptionServiceInterface,
        technical_spec_repository: TechnicalSpecRepositoryInterface,
        agent_client_factory: AgentClientFactoryInterface,
    ):
        self.get_final_backlog = get_final_backlog
        self.agent_config_repository = agent_config_repository
        self.encryption_service = encryption_service
        self.technical_spec_repository = technical_spec_repository
        self.agent_client_factory = agent_client_factory

    async def execute(
        self, project_id: UUID, user_id: UUID, epic_id: UUID | None = None
    ) -> list[TechnicalSpec]:
        backlog = await self.get_final_backlog.execute(project_id)
        groups = [g for g in backlog.epics if epic_id is None or g.epic.id == epic_id]
        if not groups:
            raise EntityNotFoundException(f"Épica {epic_id} no encontrada en el backlog final")

        params = await resolve_agent_params(
            user_id, self.agent_config_repository, self.encryption_service
        )
        client = self.agent_client_factory.get_client(params.provider)
        context = project_context(backlog.project)

        saved = []
        for group in groups:
            result = await client.generate_epic_spec(_to_epic_to_specify(group), context, params)
            saved.append(
                await self.technical_spec_repository.upsert(
                    TechnicalSpec(
                        id=uuid4(),
                        project_id=project_id,
                        epic_id=group.epic.id,
                        overview=result.overview,
                        components=result.components,
                        data_model=result.data_model,
                        api_endpoints=result.api_endpoints,
                        risks=result.risks,
                        stories=[
                            StorySpec(
                                story_id=UUID(s.story_id),
                                technical_notes=s.technical_notes,
                                tasks=s.tasks,
                                tests=s.tests,
                            )
                            for s in result.stories
                        ],
                        generated_at=datetime.now(timezone.utc),
                    )
                )
            )
        return saved
