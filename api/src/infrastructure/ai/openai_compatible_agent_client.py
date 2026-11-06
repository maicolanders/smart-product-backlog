from openai import APIError, APIStatusError, AsyncOpenAI

from src.domain.exceptions import ExternalServiceException
from src.domain.services.agent_client import (
    AgentCallParams,
    AgentClientInterface,
    ClassificationResult,
    EpicDraft,
    EpicSpecResult,
    EpicToSpecify,
    EstimationResult,
    PrioritizationResult,
    StoryToClassify,
    StoryToEstimate,
    StoryToPrioritize,
)
from src.infrastructure.ai.backlog_prompt import (
    SYSTEM_PROMPT as BACKLOG_SYSTEM_PROMPT,
)
from src.infrastructure.ai.backlog_prompt import build_user_prompt, parse_backlog_response
from src.infrastructure.ai.classification_prompt import (
    SYSTEM_PROMPT as CLASSIFICATION_SYSTEM_PROMPT,
)
from src.infrastructure.ai.classification_prompt import (
    build_classification_prompt,
    parse_classification_response,
)
from src.infrastructure.ai.estimation_prompt import (
    SYSTEM_PROMPT as ESTIMATION_SYSTEM_PROMPT,
)
from src.infrastructure.ai.estimation_prompt import (
    build_estimation_prompt,
    parse_estimation_response,
)
from src.infrastructure.ai.prioritization_prompt import (
    SYSTEM_PROMPT as PRIORITIZATION_SYSTEM_PROMPT,
)
from src.infrastructure.ai.prioritization_prompt import (
    build_prioritization_prompt,
    parse_prioritization_response,
)
from src.infrastructure.ai.spec_prompt import SYSTEM_PROMPT as SPEC_SYSTEM_PROMPT
from src.infrastructure.ai.spec_prompt import build_spec_prompt, parse_spec_response

_DEEPSEEK_BASE_URL = "https://api.deepseek.com/v1"
_DEFAULT_MODELS = {
    "openai": "gpt-4o-mini",
    "deepseek": "deepseek-chat",
}


class OpenAICompatibleAgentClient(AgentClientInterface):
    """Cliente para cualquier proveedor que exponga una API compatible con
    /v1/chat/completions de OpenAI: OpenAI, DeepSeek, Ollama (servidor
    local) y proveedores "otro" que el usuario apunte con su propia
    base_url."""

    async def generate_backlog_draft(
        self, corpus_text: str, params: AgentCallParams
    ) -> list[EpicDraft]:
        content = await self._complete(
            BACKLOG_SYSTEM_PROMPT, build_user_prompt(corpus_text), params
        )
        return parse_backlog_response(content)

    async def classify_user_stories(
        self, stories: list[StoryToClassify], params: AgentCallParams
    ) -> list[ClassificationResult]:
        content = await self._complete(
            CLASSIFICATION_SYSTEM_PROMPT, build_classification_prompt(stories), params
        )
        valid_ids = {story.id for story in stories}
        return parse_classification_response(content, valid_ids)

    async def estimate_user_stories(
        self, stories: list[StoryToEstimate], project_context: str, params: AgentCallParams
    ) -> list[EstimationResult]:
        content = await self._complete(
            ESTIMATION_SYSTEM_PROMPT,
            build_estimation_prompt(stories, project_context),
            params,
        )
        return parse_estimation_response(content, {s.id: s.story_type for s in stories})

    async def prioritize_user_stories(
        self, stories: list[StoryToPrioritize], project_context: str, params: AgentCallParams
    ) -> list[PrioritizationResult]:
        content = await self._complete(
            PRIORITIZATION_SYSTEM_PROMPT,
            build_prioritization_prompt(stories, project_context),
            params,
        )
        return parse_prioritization_response(content, {story.id for story in stories})

    async def generate_epic_spec(
        self, epic: EpicToSpecify, project_context: str, params: AgentCallParams
    ) -> EpicSpecResult:
        content = await self._complete(
            SPEC_SYSTEM_PROMPT, build_spec_prompt(epic, project_context), params
        )
        return parse_spec_response(content, {story.id for story in epic.stories})

    async def _complete(
        self, system_prompt: str, user_prompt: str, params: AgentCallParams
    ) -> str:
        base_url, api_key = self._resolve_connection(params)
        model = params.model_name or _DEFAULT_MODELS.get(params.provider, "gpt-4o-mini")

        client = AsyncOpenAI(api_key=api_key, base_url=base_url)
        try:
            response = await client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=0.2,
            )
        except APIStatusError as exc:
            raise ExternalServiceException(
                f"El proveedor de IA respondió con un error ({exc.status_code}): "
                f"{exc.message}"
            ) from exc
        except APIError as exc:
            raise ExternalServiceException(
                f"No se pudo contactar al proveedor de IA: {exc.message}"
            ) from exc

        content = response.choices[0].message.content if response.choices else None
        if not content:
            raise ExternalServiceException("El agente de IA devolvió una respuesta vacía.")
        return content

    @staticmethod
    def _resolve_connection(params: AgentCallParams) -> tuple[str | None, str]:
        if params.provider == "deepseek":
            return _DEEPSEEK_BASE_URL, params.api_key or ""
        if params.provider in ("ollama", "otro") and params.base_url:
            # Servidores locales/self-hosted normalmente no exigen key; el
            # SDK de OpenAI igual requiere un valor no vacío.
            return params.base_url, params.api_key or "local"
        return None, params.api_key or ""
