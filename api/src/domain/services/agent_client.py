from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass
class StoryDraft:
    role: str
    need: str
    benefit: str


@dataclass
class EpicDraft:
    title: str
    description: str | None
    stories: list[StoryDraft] = field(default_factory=list)


@dataclass
class AgentCallParams:
    provider: str
    model_name: str | None
    api_key: str | None
    base_url: str | None


class AgentClientInterface(ABC):
    @abstractmethod
    async def generate_backlog_draft(
        self, corpus_text: str, params: AgentCallParams
    ) -> list[EpicDraft]:
        """Envía el corpus al proveedor de IA configurado y devuelve un
        borrador de Épicas con sus Historias de Usuario."""
        pass


class AgentClientFactoryInterface(ABC):
    @abstractmethod
    def get_client(self, provider: str) -> AgentClientInterface:
        """Devuelve el cliente adecuado para el proveedor dado, o lanza
        ExternalServiceException si no está soportado."""
        pass
