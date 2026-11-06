from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, model_validator

AgentProvider = Literal[
    "openai", "anthropic", "gemini", "deepseek", "ollama", "huggingface", "otro"
]

# Proveedores locales/self-hosted: se conectan por base_url y normalmente
# no requieren api_key.
LOCAL_PROVIDERS = {"ollama", "huggingface"}


class CreateAgentConfigRequestDTO(BaseModel):
    provider: AgentProvider
    model_name: str | None = Field(default=None, max_length=100)
    base_url: str | None = Field(default=None, max_length=500)
    api_key: str | None = Field(default=None, max_length=2000)

    @model_validator(mode="after")
    def _validate_credentials(self) -> "CreateAgentConfigRequestDTO":
        if self.provider not in LOCAL_PROVIDERS and not self.api_key:
            raise ValueError(
                f"El proveedor '{self.provider}' requiere una API key"
            )
        if self.provider in LOCAL_PROVIDERS and not self.base_url:
            raise ValueError(
                f"El proveedor '{self.provider}' requiere una base_url"
            )
        return self


class UpdateAgentConfigRequestDTO(BaseModel):
    is_active: bool


class AgentConfigResponseDTO(BaseModel):
    id: str
    provider: AgentProvider
    model_name: str | None
    base_url: str | None
    has_api_key: bool
    is_active: bool
    created_at: datetime
