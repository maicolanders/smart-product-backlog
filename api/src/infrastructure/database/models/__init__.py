"""
Importar este paquete registra todos los modelos ORM en Base.metadata.
Necesario para que SQLAlchemy resuelva ForeignKey("tabla.columna") por
nombre de tabla entre modelos (p. ej. user.team_id -> team.id), incluso
cuando un módulo no importa el otro modelo directamente.
"""

from src.infrastructure.database.models.team_model import TeamModel
from src.infrastructure.database.models.user_model import UserModel

__all__ = ["TeamModel", "UserModel"]
