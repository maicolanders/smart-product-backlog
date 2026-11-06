from src.domain.services.prioritization_rubric import PRIORITIZATION_METHODS
from src.domain.services.project_templates import PROJECT_TEMPLATES, find_template

PROJECT_TYPES = {"web", "mobile", "interno", "otro"}


def test_templates_use_known_types_and_methods():
    methods = {m.key for m in PRIORITIZATION_METHODS}
    keys = [t.key for t in PROJECT_TEMPLATES]
    assert len(keys) == len(set(keys))
    for template in PROJECT_TEMPLATES:
        assert template.project_type in PROJECT_TYPES
        assert template.prioritization_method in methods


def test_find_template():
    assert find_template("mvp_web").name == "MVP de producto web"
    assert find_template("no-existe") is None
