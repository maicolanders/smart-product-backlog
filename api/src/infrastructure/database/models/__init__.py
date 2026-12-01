"""
Importar este paquete registra todos los modelos ORM en Base.metadata.
Necesario para que SQLAlchemy resuelva ForeignKey("tabla.columna") por
nombre de tabla entre modelos (p. ej. team_member.team_id -> team.id),
incluso cuando un módulo no importa el otro modelo directamente.
"""

from src.infrastructure.database.models.agent_config_model import AgentConfigModel
from src.infrastructure.database.models.ceremony_model import (
    CeremonyModel,
    DailyEntryModel,
    HealthScoreModel,
    RetroItemModel,
)
from src.infrastructure.database.models.classification_model import ClassificationModel
from src.infrastructure.database.models.defect_model import DefectModel
from src.infrastructure.database.models.epic_model import EpicModel
from src.infrastructure.database.models.estimation_model import EstimationModel
from src.infrastructure.database.models.hitl_validation_model import HitlValidationModel
from src.infrastructure.database.models.pipeline_run_model import PipelineRunModel
from src.infrastructure.database.models.pipeline_stage_model import PipelineStageModel
from src.infrastructure.database.models.prioritization_model import PrioritizationModel
from src.infrastructure.database.models.project_member_model import ProjectMemberModel
from src.infrastructure.database.models.project_model import ProjectModel
from src.infrastructure.database.models.source_model import SourceModel
from src.infrastructure.database.models.sprint_model import (
    SprintItemEventModel,
    SprintItemModel,
    SprintModel,
)
from src.infrastructure.database.models.team_member_model import TeamMemberModel
from src.infrastructure.database.models.technical_spec_model import TechnicalSpecModel
from src.infrastructure.database.models.team_model import TeamModel
from src.infrastructure.database.models.team_project_model import TeamProjectModel
from src.infrastructure.database.models.user_model import UserModel
from src.infrastructure.database.models.user_story_model import UserStoryModel

__all__ = [
    "AgentConfigModel",
    "CeremonyModel",
    "ClassificationModel",
    "DailyEntryModel",
    "DefectModel",
    "EpicModel",
    "EstimationModel",
    "HealthScoreModel",
    "HitlValidationModel",
    "PipelineRunModel",
    "PipelineStageModel",
    "PrioritizationModel",
    "ProjectMemberModel",
    "ProjectModel",
    "RetroItemModel",
    "SourceModel",
    "SprintItemEventModel",
    "SprintItemModel",
    "SprintModel",
    "TeamMemberModel",
    "TechnicalSpecModel",
    "TeamModel",
    "TeamProjectModel",
    "UserModel",
    "UserStoryModel",
]
