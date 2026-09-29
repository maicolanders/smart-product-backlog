from datetime import datetime, timezone
from uuid import UUID, uuid4

from src.domain.exceptions import EntityNotFoundException
from src.domain.models.source import UPLOADED, Source
from src.domain.repositories.project_member_repository import (
    ProjectMemberRepositoryInterface,
)
from src.domain.repositories.project_repository import ProjectRepositoryInterface
from src.domain.repositories.source_repository import SourceRepositoryInterface
from src.domain.services.file_storage import FileStorageInterface


class UploadSourceUseCase:
    def __init__(
        self,
        project_repository: ProjectRepositoryInterface,
        source_repository: SourceRepositoryInterface,
        member_repository: ProjectMemberRepositoryInterface,
        file_storage: FileStorageInterface,
    ):
        self.project_repository = project_repository
        self.source_repository = source_repository
        self.member_repository = member_repository
        self.file_storage = file_storage

    async def execute(
        self,
        project_id: UUID,
        uploaded_by_user_id: UUID,
        source_type: str,
        file_name: str,
        content: bytes,
    ) -> Source:
        project = await self.project_repository.get_by_id(str(project_id))
        if not project:
            raise EntityNotFoundException(f"Proyecto {project_id} no encontrado")

        storage_path = await self.file_storage.save(
            project_id=str(project_id), file_name=file_name, content=content
        )

        member = await self.member_repository.get_by_project_and_user(
            str(project_id), str(uploaded_by_user_id)
        )

        source = Source(
            id=uuid4(),
            project_id=project_id,
            type=source_type,
            file_name=file_name,
            storage_path=storage_path,
            status=UPLOADED,
            created_at=datetime.now(timezone.utc),
            uploaded_by=member.id if member else None,
        )
        return await self.source_repository.create(source)
