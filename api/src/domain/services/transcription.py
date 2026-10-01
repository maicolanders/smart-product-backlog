from abc import ABC, abstractmethod


class TranscriptionServiceInterface(ABC):
    @abstractmethod
    async def transcribe(self, content: bytes) -> str:
        """Transcribe un archivo de audio a texto plano."""
        pass
