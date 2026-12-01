from datetime import date
from typing import Literal

from pydantic import BaseModel, Field

BoardStatus = Literal["todo", "in_progress", "review", "done"]
ReviewResult = Literal["accepted", "rejected"]
CeremonyType = Literal["planning", "review", "retro"]
RetroCategory = Literal["went_well", "to_improve", "action"]
Severity = Literal["baja", "media", "alta"]


# ---- Requests ----


class CreateSprintRequestDTO(BaseModel):
    goal: str | None = Field(default=None, max_length=500)
    start_date: date
    end_date: date
    story_ids: list[str] = Field(min_length=1, max_length=200)
    notes: str | None = Field(default=None, max_length=5000)


class UpdateSprintItemRequestDTO(BaseModel):
    board_status: BoardStatus | None = None
    review_result: ReviewResult | None = None
    # True para quitar el resultado de la Review.
    clear_review: bool = False


class CeremonyNotesRequestDTO(BaseModel):
    type: CeremonyType
    notes: str | None = Field(default=None, max_length=5000)


class DailyEntryRequestDTO(BaseModel):
    date: date
    yesterday: str | None = Field(default=None, max_length=2000)
    today: str | None = Field(default=None, max_length=2000)
    blockers: str | None = Field(default=None, max_length=2000)
    mood: int = Field(ge=1, le=5)


class RetroItemRequestDTO(BaseModel):
    category: RetroCategory
    text: str = Field(min_length=1, max_length=1000)
    owner_id: str | None = None


class RetroItemUpdateRequestDTO(BaseModel):
    done: bool


class HealthCheckRequestDTO(BaseModel):
    scores: dict[str, int] = Field(min_length=1)


class DefectRequestDTO(BaseModel):
    title: str = Field(min_length=1, max_length=500)
    severity: Severity = "media"
    escaped: bool = False
    story_id: str | None = None


class DefectUpdateRequestDTO(BaseModel):
    resolved: bool | None = None
    escaped: bool | None = None


# ---- Responses ----


class ScrumStoryDTO(BaseModel):
    id: str
    priority: int | None
    epic_title: str
    role: str | None
    need: str | None
    story_type: str | None
    story_points: int
    assignee_id: str | None
    assignee_name: str | None


class SprintSummaryDTO(BaseModel):
    id: str
    number: int
    goal: str | None
    status: str
    start_date: date
    end_date: date
    committed_points: int
    planned_points: int
    completed_points: int
    completed_stories: int
    carry_over_stories: int
    carry_over_points: int
    accepted: int
    rejected: int
    defects: int
    escaped_defects: int
    avg_cycle_days: float | None
    avg_mood: float | None


class AvailableStoryDTO(BaseModel):
    story: ScrumStoryDTO
    carried_over: bool


class ScrumOverviewDTO(BaseModel):
    sprints: list[SprintSummaryDTO]
    available: list[AvailableStoryDTO]
    suggested_capacity: int


class SprintDTO(BaseModel):
    id: str
    number: int
    goal: str | None
    status: str
    start_date: date
    end_date: date
    committed_points: int


class SprintItemDTO(BaseModel):
    id: str
    story: ScrumStoryDTO | None
    story_points: int
    board_status: str
    review_result: str | None
    carried_over: bool
    started_at: str | None
    done_at: str | None


class MemberDTO(BaseModel):
    user_id: str
    name: str


class SprintBoardDTO(BaseModel):
    sprint: SprintDTO
    items: list[SprintItemDTO]
    members: list[MemberDTO]
    notes: dict[str, str | None]


class DailyEntryDTO(BaseModel):
    user_id: str
    user_name: str
    yesterday: str | None
    today: str | None
    blockers: str | None
    mood: int


class DailyDTO(BaseModel):
    date: date
    entries: list[DailyEntryDTO]
    # Integrantes que aún no registran su Daily ese día.
    missing: list[MemberDTO]


class RetroItemDTO(BaseModel):
    id: str
    category: str
    text: str
    owner_id: str | None
    owner_name: str | None
    done: bool


class RetroDTO(BaseModel):
    notes: str | None
    items: list[RetroItemDTO]
    dimensions: list[str]
    my_scores: dict[str, int]
    team_scores: dict[str, float]
    respondents: int
    members: list[MemberDTO]


class DefectDTO(BaseModel):
    id: str
    story_id: str | None
    title: str
    severity: str
    escaped: bool
    created_at: str | None
    resolved_at: str | None


# ---- Métricas ----


class DayPointDTO(BaseModel):
    day: date
    value: float


class AgingItemDTO(BaseModel):
    story: ScrumStoryDTO | None
    board_status: str
    days: int


class BlockerDTO(BaseModel):
    user_name: str
    day: date
    text: str


class ActiveSprintDTO(BaseModel):
    id: str
    number: int
    goal: str | None
    start_date: date
    end_date: date
    total_points: int
    done_points: int
    progress_percent: int
    elapsed_percent: int
    overdue: bool
    status_counts: dict[str, int]
    burndown: list[DayPointDTO]
    wip_trend: list[DayPointDTO]
    aging: list[AgingItemDTO]
    blockers: list[BlockerDTO]


class FlowDTO(BaseModel):
    wip: int
    avg_cycle_days: float | None
    median_cycle_days: float | None
    avg_throughput: float | None


class VelocityDTO(BaseModel):
    average: float | None
    say_do_percent: int | None
    suggested_capacity: int


class QualityDTO(BaseModel):
    acceptance_percent: int | None
    accepted: int
    rejected: int
    defects: int
    escaped_defects: int
    open_defects: int
    carry_over_percent: int | None


class HealthDimensionDTO(BaseModel):
    dimension: str
    current: float | None
    previous: float | None


class TeamHealthDTO(BaseModel):
    avg_mood: float | None
    previous_mood: float | None
    health: list[HealthDimensionDTO]


class MemberMetricsDTO(BaseModel):
    user_id: str
    name: str
    assigned_stories: int
    assigned_points: int
    wip: int
    completed_stories: int
    completed_points: int
    avg_cycle_days: float | None
    blockers: int
    avg_mood: float | None
    dailies: int


class ScrumMetricsDTO(BaseModel):
    project_name: str
    current_sprint_number: int | None
    sprints: list[SprintSummaryDTO]
    active: ActiveSprintDTO | None
    flow: FlowDTO
    velocity: VelocityDTO
    quality: QualityDTO
    team: TeamHealthDTO
    members: list[MemberMetricsDTO]
