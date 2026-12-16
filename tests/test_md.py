from types import SimpleNamespace

from generators.html.builder import StaticTemplateRenderer
from generators.html.markdown import markdown_mixin
from generators.util.md import markdown_attribute_parser, readable_item_names, readable_title


def test_sibling_paragraphs_are_separated_by_a_space():
    mdp = markdown_attribute_parser(data="# IfcX\n\nA need.\n\nHISTORY: IFC4 removed it.\n")
    assert mdp.definition() == "A need. HISTORY: IFC4 removed it."


ENUM_PAGE = "# IfcXTypeEnum\n<dfn>X Type</dfn>\n\nA need.\n\n## Items\n\n### SOLIDWALL\n<dfn>Solid Wall</dfn>\n\n### PLAIN\n\n<dfn> Plain </dfn>\nA wall.\n"


def test_dfn_line_is_not_part_of_a_definition():
    assert markdown_attribute_parser(data=ENUM_PAGE).definition() == "A need."
    assert markdown_attribute_parser(data="Town\n====\n<dfn>Town</dfn>\n\nName of the town.\n").definition() == "Name of the town."
    assert dict(markdown_attribute_parser(data=ENUM_PAGE, heading_name="Items")) == {"SOLIDWALL": "", "PLAIN": "A wall."}


def test_readable_names_from_title_and_items():
    assert readable_title(ENUM_PAGE) == "X Type"
    assert readable_title("# IfcActor\n\n<dfn>Actor</dfn>\n") == "Actor"
    assert readable_title("Town\n==\n<dfn>Town</dfn>\n") == "Town"
    assert readable_title("# IfcActor\n\nAn actor is.\n") is None
    assert readable_item_names(ENUM_PAGE) == {"SOLIDWALL": "Solid Wall", "PLAIN": "Plain"}


def test_html_enum_rows_show_the_name_and_keep_the_empty_description():
    class Renderer(markdown_mixin):
        get_type_values = StaticTemplateRenderer.get_type_values
        base = ""
        structure = {"type_values": {"IfcXTypeEnum": ["SOLIDWALL", "PLAIN"]}}
        numberer = SimpleNamespace(generate=lambda: "1")

    values = Renderer().get_type_values("IfcXTypeEnum", ENUM_PAGE)["schema_values"]
    assert [(v["name"], v["readable_name"], v["description"]) for v in values] == [
        ("SOLIDWALL", "Solid Wall", ""),
        ("PLAIN", "Plain", "<p>A wall.</p>"),
    ]
