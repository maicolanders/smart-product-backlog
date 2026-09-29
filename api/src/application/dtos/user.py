from pydantic import BaseModel


class UserSearchResponseDTO(BaseModel):
    id: str
    first_name: str
    last_name: str
    email: str
