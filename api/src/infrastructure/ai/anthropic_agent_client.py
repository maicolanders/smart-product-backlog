from anthropic import APIError, APIStatusError, AsyncAnthropic

from src.domain.exceptions import ExternalServiceException
from src.domain.services.agent_client import AgentCallParams, AgentClientInterface, EpicDraft
from src.infrastructure.ai.backlog_prompt import (
    SYSTEM_PROMPT,
    build_user_prompt,
    parse_backlog_response,
)

_DEFAULT_MODEL = "claude-sonnet-5-5"
_MAX_TOKENS = 8192


class AnthropicAgentClient(AgentClientInterface):
    async def generate_backlog_draft(
        self, corpus_text: str, params: AgentCallParams
    ) -> list[EpicDraft]:
        client = AsyncAnthropic(api_key=params.api_key or "")
        try:
            response = await client.messages.create(
                model=params.model_name or _DEFAULT_MODEL,
                max_tokens=_MAX_TOKENS,
                system=SYSTEM_PROMPT,
                messages=[{"role": "user", "content": build_user_prompt(corpus_text)}],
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

        text = "".join(
            block.text for block in response.content if getattr(block, "type", None) == "text"
        )
        if not text.strip():
            raise ExternalServiceException("El agente de IA devolvió una respuesta vacía.")
        return parse_backlog_response(text)
