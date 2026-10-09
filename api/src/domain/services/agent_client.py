from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass
class StoryDraft:
    role: str
    need: str
    benefit: str
    acceptance_criteria: list[str] = field(default_factory=list)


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


@dataclass
class StoryToClassify:
    id: str
    role: str | None
    need: str | None
    benefit: str | None


@dataclass
class ClassificationResult:
    story_id: str
    type: str
    justification: str | None


class AgentClientInterface(ABC):
    @abstractmethod
    async def generate_backlog_draft(
        self, corpus_text: str, params: AgentCallParams
    ) -> list[EpicDraft]:
        """Envía el corpus al proveedor de IA configurado y devuelve un
        borrador de Épicas con sus Historias de Usuario."""
        pass

    @abstractmethod
    async def classify_user_stories(
        self, stories: list[StoryToClassify], params: AgentCallParams
    ) -> list[ClassificationResult]:
        """Clasifica cada historia como 'IA' o 'Tradicional' (etapa 2),
        con una justificación breve."""
        pass


class AgentClientFactoryInterface(ABC):
    @abstractmethod
    def get_client(self, provider: str) -> AgentClientInterface:
        """Devuelve el cliente adecuado para el proveedor dado, o lanza
        ExternalServiceException si no está soportado."""
        pass
