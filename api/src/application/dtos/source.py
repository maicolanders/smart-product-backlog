from datetime import datetime
from typing import Literal

from pydantic import BaseModel

SourceType = Literal["audio", "documentos", "imagenes", "texto"]


class SourceResponseDTO(BaseModel):
    id: str
    project_id: str
    type: str
    file_name: str | None
    status: str
    created_at: datetime
