from dataclasses import dataclass
from uuid import UUID


@dataclass
class TeamProject:
    id: UUID
    team_id: UUID
    project_id: UUID
