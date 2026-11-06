from uuid import UUID

from fastapi import APIRouter, Depends, Response, status

from src.application.dtos.agent_config import (
    AgentConfigResponseDTO,
    CreateAgentConfigRequestDTO,
    UpdateAgentConfigRequestDTO,
)
from src.application.use_cases.create_agent_config import CreateAgentConfigUseCase
from src.application.use_cases.list_agent_configs import ListAgentConfigsUseCase
from src.application.use_cases.manage_agent_config import (
    DeleteAgentConfigUseCase,
    SetAgentConfigActiveUseCase,
)
from src.domain.models.agent_config import AgentConfig
from src.domain.models.user import User
from src.presentation.api.v1.errors import HANDLED_EXCEPTIONS, to_http_exception
from src.presentation.dependencies import (
    get_create_agent_config_use_case,
    get_current_user,
    get_delete_agent_config_use_case,
    get_list_agent_configs_use_case,
    get_set_agent_config_active_use_case,
)

router = APIRouter(prefix="/agent-configs", tags=["Agent Configs"])


def _to_response(config: AgentConfig) -> AgentConfigResponseDTO:
    return AgentConfigResponseDTO(
        id=str(config.id),
        provider=config.provider,
        model_name=config.model_name,
        base_url=config.base_url,
        has_api_key=bool(config.api_key_encrypted),
        is_active=config.is_active,
        created_at=config.created_at,
    )


@router.post("", response_model=AgentConfigResponseDTO, status_code=status.HTTP_201_CREATED)
async def create_agent_config(
    payload: CreateAgentConfigRequestDTO,
    current_user: User = Depends(get_current_user),
    use_case: CreateAgentConfigUseCase = Depends(get_create_agent_config_use_case),
):
    config = await use_case.execute(
        user_id=current_user.id,
        provider=payload.provider,
        model_name=payload.model_name,
        base_url=payload.base_url,
        api_key=payload.api_key,
    )
    return _to_response(config)


@router.get("", response_model=list[AgentConfigResponseDTO])
async def list_agent_configs(
    current_user: User = Depends(get_current_user),
    use_case: ListAgentConfigsUseCase = Depends(get_list_agent_configs_use_case),
):
    configs = await use_case.execute(current_user.id)
    return [_to_response(config) for config in configs]


@router.patch("/{config_id}", response_model=AgentConfigResponseDTO)
async def update_agent_config(
    config_id: UUID,
    payload: UpdateAgentConfigRequestDTO,
    current_user: User = Depends(get_current_user),
    use_case: SetAgentConfigActiveUseCase = Depends(get_set_agent_config_active_use_case),
):
    """Activa o inactiva el agente (p. ej. si su API key venció)."""
    try:
        config = await use_case.execute(current_user.id, config_id, payload.is_active)
    except HANDLED_EXCEPTIONS as exc:
        raise to_http_exception(exc) from exc
    return _to_response(config)


@router.delete("/{config_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_agent_config(
    config_id: UUID,
    current_user: User = Depends(get_current_user),
    use_case: DeleteAgentConfigUseCase = Depends(get_delete_agent_config_use_case),
):
    try:
        await use_case.execute(current_user.id, config_id)
    except HANDLED_EXCEPTIONS as exc:
        raise to_http_exception(exc) from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)
