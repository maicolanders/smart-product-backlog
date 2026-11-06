from uuid import UUID

from src.application.use_cases.get_smart_backlog import GetSmartBacklogUseCase, SmartBacklog
from src.domain.exceptions import BusinessRuleViolationException


class GetFinalBacklogUseCase:
    """Versión final del backlog (aprobada en la HITL 5). La exportación, el
    reporte y la spec técnica solo están disponibles a partir de ella."""

    def __init__(self, get_smart_backlog: GetSmartBacklogUseCase):
        self.get_smart_backlog = get_smart_backlog

    async def execute(self, project_id: UUID) -> SmartBacklog:
        backlog = await self.get_smart_backlog.execute(project_id)
        if not backlog.approved:
            raise BusinessRuleViolationException(
                "El backlog todavía no tiene aprobación final. Apruébalo en la etapa 5 "
                "para continuar."
            )
        return backlog
