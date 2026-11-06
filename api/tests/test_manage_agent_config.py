import asyncio
from datetime import datetime, timezone
from uuid import uuid4

import pytest

from src.application.use_cases.manage_agent_config import (
    DeleteAgentConfigUseCase,
    SetAgentConfigActiveUseCase,
)
from src.domain.exceptions import BusinessRuleViolationException, EntityNotFoundException
from src.domain.models.agent_config import AgentConfig
from src.domain.repositories.agent_config_repository import AgentConfigRepositoryInterface


class InMemoryRepo(AgentConfigRepositoryInterface):
    def __init__(self, configs, assigned=0):
        self.configs = {str(c.id): c for c in configs}
        self.assigned = assigned

    async def create(self, config):
        self.configs[str(config.id)] = config
        return config

    async def list_by_user(self, user_id):
        return [c for c in self.configs.values() if str(c.user_id) == user_id]

    async def get_by_id(self, config_id):
        return self.configs.get(config_id)

    async def update(self, config):
        self.configs[str(config.id)] = config
        return config

    async def delete(self, config_id):
        self.configs.pop(config_id)

    async def count_assigned_stories(self, config_id):
        return self.assigned


def _config(user_id):
    return AgentConfig(
        id=uuid4(), user_id=user_id, provider="openai", model_name=None, base_url=None,
        api_key_encrypted="x", is_active=True, created_at=datetime.now(timezone.utc),
    )


def test_deactivate_own_config():
    owner = uuid4()
    config = _config(owner)
    repo = InMemoryRepo([config])
    updated = asyncio.run(SetAgentConfigActiveUseCase(repo).execute(owner, config.id, False))
    assert updated.is_active is False


def test_cannot_manage_other_users_config():
    config = _config(uuid4())
    repo = InMemoryRepo([config])
    with pytest.raises(EntityNotFoundException):
        asyncio.run(SetAgentConfigActiveUseCase(repo).execute(uuid4(), config.id, False))
    with pytest.raises(EntityNotFoundException):
        asyncio.run(DeleteAgentConfigUseCase(repo).execute(uuid4(), config.id))


def test_delete_config():
    owner = uuid4()
    config = _config(owner)
    repo = InMemoryRepo([config])
    asyncio.run(DeleteAgentConfigUseCase(repo).execute(owner, config.id))
    assert repo.configs == {}


def test_delete_blocked_when_agent_owns_classified_stories():
    owner = uuid4()
    config = _config(owner)
    repo = InMemoryRepo([config], assigned=2)
    with pytest.raises(BusinessRuleViolationException):
        asyncio.run(DeleteAgentConfigUseCase(repo).execute(owner, config.id))
    assert str(config.id) in repo.configs
