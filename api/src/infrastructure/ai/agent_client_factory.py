from src.domain.exceptions import ExternalServiceException
from src.domain.services.agent_client import AgentClientFactoryInterface, AgentClientInterface
from src.infrastructure.ai.anthropic_agent_client import AnthropicAgentClient
from src.infrastructure.ai.openai_compatible_agent_client import (
    OpenAICompatibleAgentClient,
)

_OPENAI_COMPATIBLE_PROVIDERS = {"openai", "deepseek", "ollama", "otro"}

# gemini y huggingface todavía no tienen cliente propio: requieren sus
# propios SDK/formato de respuesta y quedan para un siguiente ajuste.
_UNSUPPORTED_PROVIDERS = {"gemini", "huggingface"}


class AgentClientFactory(AgentClientFactoryInterface):
    def get_client(self, provider: str) -> AgentClientInterface:
        if provider == "anthropic":
            return AnthropicAgentClient()
        if provider in _OPENAI_COMPATIBLE_PROVIDERS:
            return OpenAICompatibleAgentClient()
        if provider in _UNSUPPORTED_PROVIDERS:
            raise ExternalServiceException(
                f"El proveedor '{provider}' todavía no está soportado para "
                "generar el backlog automáticamente. Usa OpenAI, Claude, "
                "DeepSeek u Ollama mientras tanto."
            )
        raise ExternalServiceException(f"Proveedor de IA desconocido: '{provider}'")
