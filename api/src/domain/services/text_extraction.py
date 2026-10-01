from abc import ABC, abstractmethod


class TextExtractionServiceInterface(ABC):
    @abstractmethod
    async def extract(self, file_name: str, content: bytes) -> str:
        """Extrae el texto plano de un documento (PDF, DOCX, XLSX, TXT...)."""
        pass
