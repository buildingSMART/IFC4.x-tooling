from pathlib import Path

import pytest
from jinja2 import Environment, FileSystemLoader, select_autoescape

TEMPLATES = Path(__file__).resolve().parents[1] / "templates"


def render(**context):
    # as in generators/html/builder.py
    environment = Environment(loader=FileSystemLoader(str(TEMPLATES)), autoescape=select_autoescape(["html", "xml"]), trim_blocks=True, lstrip_blocks=True)
    environment.filters["slugify"] = lambda value: str(value).lower().replace(" ", "-")
    defaults = dict(
        path="docs/schemas/core/IfcKernel/Entities/IfcRoot.md", branch="ifc4.4-main",
        target_repo="buildingSMART/IFC4.x-development", is_iso=False, navigation=[],
        languages=[], get_language_icon=lambda *_: "", get_page_history=lambda _path: None,
    )
    return environment.get_template("main.html").render(**{**defaults, **context})


@pytest.mark.parametrize("is_preview", [False, True])
def test_preview_has_a_feedback_button_instead_of_the_edit_link(is_preview):
    html = render(is_preview=is_preview)
    assert ("Edit on Github" in html) is not is_preview
    assert ('data-tf-popup="PZ1VdVG9"' in html) is is_preview
    assert ("embed.typeform.com" in html) is is_preview
    assert ("This is a preview version of the IFC specification" in html) is is_preview
    assert ("Is this page difficult to understand?" in html) is not is_preview


def test_iso_build_has_neither():
    html = render(is_iso=True, is_preview=False)
    assert "Edit on Github" not in html
    assert "data-tf-popup" not in html
