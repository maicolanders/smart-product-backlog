from abc import ABC, abstractmethod
from dataclasses import dataclass, field

from src.domain.models.estimation import EstimationFactor, EstimationQuestion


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


@dataclass
class StoryToEstimate:
    id: str
    story_type: str | None
    epic_title: str
    role: str | None
    need: str | None
    benefit: str | None
    acceptance_criteria: list[str] = field(default_factory=list)
    # Preguntas previas del agente ya respondidas por el equipo.
    answered_questions: list[EstimationQuestion] = field(default_factory=list)


@dataclass
class EstimationResult:
    story_id: str
    factors: list[EstimationFactor]
    questions: list[str]
    confidence: str | None


@dataclass
class StoryToPrioritize:
    id: str
    story_type: str | None
    epic_title: str
    role: str | None
    need: str | None
    benefit: str | None
    acceptance_criteria: list[str] = field(default_factory=list)
    story_points: int | None = None
    answered_questions: list[EstimationQuestion] = field(default_factory=list)


@dataclass
class PrioritizationResult:
    story_id: str
    factors: list[EstimationFactor]
    moscow: str | None
    moscow_justification: str | None
    questions: list[str]
    confidence: str | None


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

    @abstractmethod
    async def estimate_user_stories(
        self, stories: list[StoryToEstimate], project_context: str, params: AgentCallParams
    ) -> list[EstimationResult]:
        """Valora los factores de esfuerzo de cada historia (etapa 3) con su
        justificación, y pregunta lo que no sepa en vez de inventarlo."""
        pass

    @abstractmethod
    async def prioritize_user_stories(
        self, stories: list[StoryToPrioritize], project_context: str, params: AgentCallParams
    ) -> list[PrioritizationResult]:
        """Valora el valor de negocio, la urgencia y la reducción de riesgo de
        cada historia y propone su categoría MoSCoW (etapa 4)."""
        pass


class AgentClientFactoryInterface(ABC):
    @abstractmethod
    def get_client(self, provider: str) -> AgentClientInterface:
        """Devuelve el cliente adecuado para el proveedor dado, o lanza
        ExternalServiceException si no está soportado."""
        pass
