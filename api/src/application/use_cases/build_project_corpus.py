from dataclasses import dataclass
from uuid import UUID

from src.domain.exceptions import EntityNotFoundException, ExternalServiceException
from src.domain.models.source import Source
from src.domain.repositories.source_repository import SourceRepositoryInterface
from src.domain.services.file_storage import FileStorageInterface
from src.domain.services.text_extraction import TextExtractionServiceInterface
from src.domain.services.transcription import TranscriptionServiceInterface

# Fuentes de tipo "imagenes" todavía no se analizan (requeriría un modelo
# con visión); quedan listadas en el corpus como pendientes en vez de
# omitirse en silencio, para que quede claro qué no se tuvo en cuenta.
_TEXT_READY_TYPES = {"texto", "documentos"}


@dataclass
class CorpusSection:
    source_id: UUID
    file_name: str | None
    type: str
    included: bool
    reason: str | None
    char_count: int


@dataclass
class CorpusResult:
    combined_text: str
    total_chars: int
    sections: list[CorpusSection]


def _format_section(source: Source, text: str) -> str:
    label = source.file_name or str(source.id)
    return f"### Fuente: {label} ({source.type})\n{text.strip()}"


class BuildProjectCorpusUseCase:
    def __init__(
        self,
        source_repository: SourceRepositoryInterface,
        file_storage: FileStorageInterface,
        text_extractor: TextExtractionServiceInterface,
        transcription_service: TranscriptionServiceInterface,
    ):
        self.source_repository = source_repository
        self.file_storage = file_storage
        self.text_extractor = text_extractor
        self.transcription_service = transcription_service

    async def execute(self, project_id: UUID, source_ids: list[UUID]) -> CorpusResult:
        project_sources = await self.source_repository.list_by_project(str(project_id))
        sources_by_id = {source.id: source for source in project_sources}

        requested = [sources_by_id.get(source_id) for source_id in source_ids]
        missing = [
            str(source_id)
            for source_id, source in zip(source_ids, requested)
            if source is None
        ]
        if missing:
            raise EntityNotFoundException(
                f"Fuente(s) no encontrada(s) en este proyecto: {', '.join(missing)}"
            )

        sections: list[CorpusSection] = []
        text_blocks: list[str] = []

        for source in requested:
            assert source is not None  # validado arriba
            text, reason = await self._extract_source_text(source)
            included = text is not None
            sections.append(
                CorpusSection(
                    source_id=source.id,
                    file_name=source.file_name,
                    type=source.type,
                    included=included,
                    reason=reason,
                    char_count=len(text) if text else 0,
                )
            )
            if included and text:
                text_blocks.append(_format_section(source, text))

        combined_text = "\n\n".join(text_blocks)
        return CorpusResult(
            combined_text=combined_text,
            total_chars=len(combined_text),
            sections=sections,
        )

    async def _extract_source_text(self, source: Source) -> tuple[str | None, str | None]:
        if not source.storage_path:
            return None, "La fuente no tiene un archivo asociado."

        if source.type == "imagenes":
            return None, "El análisis de imágenes todavía no está disponible."

        if source.type not in _TEXT_READY_TYPES and source.type != "audio":
            return None, f"Tipo de fuente no soportado: {source.type}"

        try:
            content = await self.file_storage.read(source.storage_path)
        except FileNotFoundError as exc:
            raise ExternalServiceException(
                f"No se encontró el archivo de la fuente '{source.file_name}' "
                "en el almacenamiento."
            ) from exc

        if source.type == "audio":
            text = await self.transcription_service.transcribe(content)
        else:
            text = await self.text_extractor.extract(source.file_name or "", content)

        if not text.strip():
            return None, "No se pudo extraer contenido de texto de esta fuente."
        return text, None
