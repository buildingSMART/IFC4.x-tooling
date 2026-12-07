from generators.util.md import markdown_attribute_parser


def test_sibling_paragraphs_are_separated_by_a_space():
    mdp = markdown_attribute_parser(data="# IfcX\n\nA need.\n\nHISTORY: IFC4 removed it.\n")
    assert mdp.definition() == "A need. HISTORY: IFC4 removed it."


ENUM_PAGE = "# IfcXTypeEnum\n<dfn>X Type</dfn>\n\nA need.\n\n## Items\n\n### SOLIDWALL\n<dfn>Solid Wall</dfn>\n\n### PLAIN\n\n<dfn> Plain </dfn>\nA wall.\n"


def test_dfn_line_is_not_part_of_a_definition():
    assert markdown_attribute_parser(data=ENUM_PAGE).definition() == "A need."
    assert markdown_attribute_parser(data="Town\n====\n<dfn>Town</dfn>\n\nName of the town.\n").definition() == "Name of the town."
    assert dict(markdown_attribute_parser(data=ENUM_PAGE, heading_name="Items")) == {"SOLIDWALL": "", "PLAIN": "A wall."}
