from pydantic import BaseModel


class SmartBacklogStoryDTO(BaseModel):
    id: str
    # Posición en el backlog (1 = más prioritaria).
    priority: int | None
    role: str | None
    need: str | None
    benefit: str | None
    acceptance_criteria: list[str]
    story_type: str | None
    status: str
    story_points: int | None
    needs_spike: bool
    moscow: str | None
    score: float | None


class SmartBacklogEpicDTO(BaseModel):
    id: str
    title: str
    description: str | None
    story_points: int
    stories: list[SmartBacklogStoryDTO]


class SmartBacklogSummaryDTO(BaseModel):
    total_epics: int
    total_stories: int
    total_story_points: int
    spikes: int
    stories_by_type: dict[str, int]
    story_points_by_type: dict[str, int]
    stories_by_moscow: dict[str, int]


class SmartBacklogResponseDTO(BaseModel):
    project_id: str
    project_name: str
    method: str
    approved: bool
    summary: SmartBacklogSummaryDTO
    epics: list[SmartBacklogEpicDTO]
