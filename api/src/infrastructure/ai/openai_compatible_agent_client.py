from openai import APIError, APIStatusError, AsyncOpenAI

from src.domain.exceptions import ExternalServiceException
from src.domain.services.agent_client import AgentCallParams, AgentClientInterface, EpicDraft
from src.infrastructure.ai.backlog_prompt import (
    SYSTEM_PROMPT,
    build_user_prompt,
    parse_backlog_response,
)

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
        base_url, api_key = self._resolve_connection(params)
        model = params.model_name or _DEFAULT_MODELS.get(params.provider, "gpt-4o-mini")

        client = AsyncOpenAI(api_key=api_key, base_url=base_url)
        try:
            response = await client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": build_user_prompt(corpus_text)},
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
        return parse_backlog_response(content)

    @staticmethod
    def _resolve_connection(params: AgentCallParams) -> tuple[str | None, str]:
        if params.provider == "deepseek":
            return _DEEPSEEK_BASE_URL, params.api_key or ""
        if params.provider in ("ollama", "otro") and params.base_url:
            # Servidores locales/self-hosted normalmente no exigen key; el
            # SDK de OpenAI igual requiere un valor no vacío.
            return params.base_url, params.api_key or "local"
        return None, params.api_key or ""
