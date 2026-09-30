import asyncio
import io
import threading

from src.domain.exceptions import ExternalServiceException
from src.domain.services.transcription import TranscriptionServiceInterface


class LocalWhisperTranscriptionService(TranscriptionServiceInterface):
    """Transcribe audio a texto localmente con faster-whisper (CPU), sin
    depender de una API externa ni de una API key adicional. El modelo se
    descarga una sola vez desde Hugging Face Hub la primera vez que se usa
    (requiere que el servidor tenga salida a internet en ese momento) y
    luego queda cacheado en disco para las siguientes transcripciones."""

    _model = None
    _model_lock = threading.Lock()

    def __init__(self, model_size: str = "base"):
        self.model_size = model_size

    def _get_model(self):
        if LocalWhisperTranscriptionService._model is None:
            with LocalWhisperTranscriptionService._model_lock:
                if LocalWhisperTranscriptionService._model is None:
                    from faster_whisper import WhisperModel

                    LocalWhisperTranscriptionService._model = WhisperModel(
                        self.model_size, device="cpu", compute_type="int8"
                    )
        return LocalWhisperTranscriptionService._model

    async def transcribe(self, content: bytes) -> str:
        try:
            return await asyncio.to_thread(self._transcribe_sync, content)
        except ExternalServiceException:
            raise
        except Exception as exc:
            raise ExternalServiceException(
                "No se pudo transcribir el audio. Si es la primera vez que se "
                "usa esta función, el servidor necesita salida a internet para "
                "descargar el modelo de transcripción (una sola vez)."
            ) from exc

    def _transcribe_sync(self, content: bytes) -> str:
        model = self._get_model()
        segments, _info = model.transcribe(io.BytesIO(content))
        return " ".join(segment.text.strip() for segment in segments).strip()
