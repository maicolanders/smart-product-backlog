import uuid


def parse_id(value: str) -> uuid.UUID | None:
    try:
        return uuid.UUID(value)
    except (ValueError, AttributeError, TypeError):
        return None


def parse_ids(values: list[str]) -> list[uuid.UUID]:
    return [parsed for value in values if (parsed := parse_id(value))]
