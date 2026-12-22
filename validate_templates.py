"""Validate concept graph edges against the IFC schema as provided by IfcOpenShell.

API: validate_templates(ifcopenshell.schema_by_name("IFC4X3_ADD2"), path).

CLI: python validate_templates.py ../path_to/docs/templates
     exit status is 1 when validation issues are found, otherwise 0.
"""

import argparse
from dataclasses import asdict, dataclass
import json
from pathlib import Path
import re

import ifcopenshell
from ifcopenshell import ifcopenshell_wrapper as W

from version import schema_version_string as SCHEMA

BLOCK = re.compile(r"\bconcept\s*\{.+?\}", re.S)
EDGE = re.compile(r"([\:\w]+)\s*\->\s*([\-\:\w]+)")

@dataclass(frozen=True)
class Issue:
    path: str
    line: int
    edge: str
    code: str
    message: str


def accepts(expected, actual):
    """Allow aggregate elements, SELECT members and entity/type specializations.

    Distinct defined types sharing a primitive (e.g. IfcLabel and IfcText)
    are not interchangeable. An actual SELECT must have every member allowed.
    """
    if isinstance(expected, W.named_type):
        return accepts(expected.declared_type(), actual)
    if isinstance(expected, W.aggregation_type):
        return accepts(expected.type_of_element(), actual)
    if isinstance(expected, W.declaration) and expected.name() == actual.name():
        return True
    if isinstance(actual, W.select_type):
        return all(accepts(expected, member) for member in actual.select_list())
    if isinstance(expected, W.select_type):
        return any(accepts(member, actual) for member in expected.select_list())
    if isinstance(expected, W.entity) and isinstance(actual, W.entity):
        parent = actual.supertype()
        return parent is not None and accepts(expected, parent)
    if isinstance(actual, W.type_declaration):
        base = actual.declared_type()
        if isinstance(base, W.named_type):
            return accepts(expected, base.declared_type())
    return False


def attribute_type(attribute):
    if isinstance(attribute, W.inverse_attribute):
        return attribute.entity_reference()
    return attribute.type_of_attribute()


def validate_text(schema, text, path : Path | str ="<string>"):
    if isinstance(path, Path) and path.parent.name == "Earthworks Cuttings":
        breakpoint()
    """Return issues for all concept blocks; template references/constraints are opaque."""
    issues = []
    for block in BLOCK.finditer(text):
        # Preserve offsets while ignoring comments and quoted labels/constraints.
        graph = re.sub(r'"(?:\\.|[^"\\])*"|//[^\n]*|/\*.*?\*/',
                       lambda m: re.sub(r"[^\n]", " ", m[0]), block[0], flags=re.S)
        for edge in EDGE.finditer(graph):
            line = text.count("\n", 0, block.start() + edge.start()) + 1
            edge_text = f"{edge[1]} -> {edge[2]}"

            def report(code, message):
                issues.append(Issue(str(path), line, edge_text, code, message))

            endpoints = []
            for token in edge.groups():
                node, _, port = token.partition(":")
                name = node.split("_", 1)[0]
                declaration = attribute = None
                if name.startswith("Ifc"):
                    try:
                        declaration = schema.declaration_by_name(name)
                    except RuntimeError:
                        report("unknown_declaration", f"{name} does not exist in {schema.name()}")
                    if declaration is not None and port:
                        if not isinstance(declaration, W.entity):
                            report("not_entity", f"{name} is not an entity; cannot access {port}")
                        else:
                            attributes = (*declaration.all_attributes(), *declaration.all_inverse_attributes())
                            attribute = next((a for a in attributes if a.name() == port), None)
                            if attribute is None:
                                report("unknown_attribute", f"{name} has no attribute {port}")
                endpoints.append((declaration, attribute, port))

            for index in (0, 1):
                owner, attribute, port = endpoints[index]
                other, other_attribute, other_port = endpoints[1 - index]
                if attribute is None or other is None:
                    continue
                expected = attribute_type(attribute)
                if not accepts(expected, other):
                    report("type_mismatch", f"{owner.name()}.{port} expects {expected}; got {other.name()}")
                if isinstance(attribute, W.inverse_attribute) and other_attribute is not None:
                    forward = attribute.attribute_reference()
                    # Check the actual FOR attribute, not merely its compatible type.
                    if other_attribute.this != forward.this:
                        report("inverse_mismatch", f"{owner.name()}.{port} is FOR "
                               f"{attribute.entity_reference().name()}.{forward.name()}, "
                               f"not {other.name()}.{other_port}")
    return issues


def validate_templates(schema, path):
    """Validate a README with graphviz template encoding or recursively validate all README.md files in a directory."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(path)
    paths = [path] if path.is_file() else sorted(path.rglob("README.md"))
    return [issue for filename in paths
            for issue in validate_text(schema, filename.read_text(encoding="utf-8-sig"), filename)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path, help="Template directory or Markdown file")
    parser.add_argument("--json", type=Path, help="Also write machine-readable issues")
    args = parser.parse_args()
    schema = ifcopenshell.schema_by_name(SCHEMA)
    issues = validate_templates(schema, args.path)
    for issue in issues:
        print(f"{issue.path}:{issue.line}: {issue.code}: {issue.message}\n  {issue.edge}")
    print(f"{len(issues)} issue(s); schema {schema.name()}")
    if args.json:
        args.json.write_text(json.dumps([asdict(i) for i in issues], indent=2) + "\n", encoding="utf-8")
    return int(bool(issues))


if __name__ == "__main__":
    raise SystemExit(main())
