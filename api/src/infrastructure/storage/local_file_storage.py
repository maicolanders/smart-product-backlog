import asyncio
import re
import uuid
from pathlib import Path

from src.domain.services.file_storage import FileStorageInterface
from src.infrastructure.config import settings

_UNSAFE_CHARS = re.compile(r"[^A-Za-z0-9._-]+")


def _sanitize_file_name(file_name: str) -> str:
    name = Path(file_name).name  # descarta cualquier componente de ruta
    name = _UNSAFE_CHARS.sub("_", name).strip("._") or "archivo"
    return name[:150]


class LocalFileStorage(FileStorageInterface):
    def __init__(self, root: str | None = None):
        self.root = Path(root or settings.storage_root)

    async def save(self, project_id: str, file_name: str, content: bytes) -> str:
        safe_name = _sanitize_file_name(file_name)
        relative_path = Path(project_id) / f"{uuid.uuid4()}_{safe_name}"
        absolute_path = self.root / relative_path

        await asyncio.to_thread(self._write, absolute_path, content)
        return str(relative_path)

    async def read(self, storage_path: str) -> bytes:
        absolute_path = self.root / storage_path
        return await asyncio.to_thread(absolute_path.read_bytes)

    @staticmethod
    def _write(path: Path, content: bytes) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
