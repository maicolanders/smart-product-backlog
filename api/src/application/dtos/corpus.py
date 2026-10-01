from pydantic import BaseModel, Field


class BuildCorpusRequestDTO(BaseModel):
    source_ids: list[str] = Field(min_length=1)


class CorpusSectionResponseDTO(BaseModel):
    source_id: str
    file_name: str | None
    type: str
    included: bool
    reason: str | None
    char_count: int


class CorpusResponseDTO(BaseModel):
    combined_text: str
    total_chars: int
    sections: list[CorpusSectionResponseDTO]
