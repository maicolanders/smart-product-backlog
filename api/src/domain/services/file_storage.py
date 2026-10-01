from abc import ABC, abstractmethod


class FileStorageInterface(ABC):
    @abstractmethod
    async def save(self, project_id: str, file_name: str, content: bytes) -> str:
        """Persiste el contenido y devuelve la ruta/clave de almacenamiento."""
        pass

    @abstractmethod
    async def read(self, storage_path: str) -> bytes:
        """Lee de vuelta el contenido guardado en esa ruta/clave."""
        pass
