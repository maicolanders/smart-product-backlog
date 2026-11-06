import pytest

from src.application.dtos.insights import EpicSpecDTO, StorySpecDTO, TechnicalSpecResponseDTO
from src.application.dtos.smart_backlog import SmartBacklogStoryDTO
from src.domain.exceptions import ExternalServiceException
from src.infrastructure.ai.spec_prompt import parse_spec_response
from src.presentation.api.v1.spec_markdown import render_spec_markdown

RESPONSE = """```json
{"overview": "Login seguro.", "components": ["API de auth", ""],
 "data_model": ["Usuario: id, email"],
 "api_endpoints": [{"method": "post", "path": "/auth/login", "description": "Inicia sesión"},
                   {"method": "FETCH", "path": "/x"}],
 "risks": ["Supuesto: SSO no requerido"],
 "stories": [{"id": "s1", "technical_notes": "JWT", "tasks": ["Endpoint"], "tests": ["Login ok"]},
             {"id": "otra", "tasks": ["x"]}]}
```"""


def test_parse_spec_response_keeps_valid_data_only():
    result = parse_spec_response(RESPONSE, {"s1"})

    assert result.overview == "Login seguro."
    assert result.components == ["API de auth"]
    assert [(e.method, e.path) for e in result.api_endpoints] == [("POST", "/auth/login")]
    assert [s.story_id for s in result.stories] == ["s1"]
    assert result.stories[0].tasks == ["Endpoint"]


def test_parse_spec_response_requires_overview():
    with pytest.raises(ExternalServiceException):
        parse_spec_response('{"components": []}', {"s1"})


def _story():
    return SmartBacklogStoryDTO(
        id="s1", priority=1, role="usuario", need="entrar", benefit="usar la app",
        acceptance_criteria=["Valida la clave"], story_type="Tradicional", status="approved",
        story_points=3, needs_spike=False, moscow="Must", score=1.5,
    )


def test_render_spec_markdown():
    spec = TechnicalSpecResponseDTO(
        project_id="p", project_name="Tienda", project_description=None,
        epics=[
            EpicSpecDTO(
                epic_id="e1", epic_title="Acceso", epic_description=None, story_points=3,
                generated=True, generated_at=None, overview="Login seguro.",
                components=["API"], data_model=[], api_endpoints=[], risks=[],
                stories=[StorySpecDTO(story=_story(), technical_notes=None,
                                      tasks=["Crear endpoint"], tests=[])],
            ),
            EpicSpecDTO(
                epic_id="e2", epic_title="Pagos", epic_description=None, story_points=0,
                generated=False, generated_at=None, overview=None, components=[],
                data_model=[], api_endpoints=[], risks=[], stories=[],
            ),
        ],
    )

    markdown = render_spec_markdown(spec)

    assert markdown.startswith("# Especificación técnica — Tienda")
    assert "## 1. Acceso" in markdown
    assert "#### P1 · Como usuario, quiero entrar, para usar la app" in markdown
    assert "- [ ] Crear endpoint" in markdown
    assert "aún no se ha generado" in markdown
