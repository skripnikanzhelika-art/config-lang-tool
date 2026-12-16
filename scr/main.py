"""CLI tool: config language to XML."""
import argparse
import sys
from pathlib import Path

from lark import Lark, Transformer
from lark.exceptions import UnexpectedInput
from xml.sax.saxutils import escape, quoteattr

GRAMMAR = r"""
    start: statement*
    statement: const_decl | const_eval
    const_decl: NAME "=" value
    const_eval: "#{" NAME "}"
    value: NUMBER | STRING | array
    array: "'(" value* ")"
    NAME: /[_a-z]+/
    NUMBER: /\d+/
    STRING: /@"[^"]*"/
    COMMENT: /<!--(.|\n)*?-->/
    %import common.WS
    %ignore WS
    %ignore COMMENT
"""


class ConfigTransformer(Transformer):
    """Builds statement tuples from parse tree."""

    def start(self, items):
        return list(items)

    def const_decl(self, items):
        return ("decl", str(items[0]), items[1])

    def const_eval(self, items):
        return ("eval", str(items[0]))

    def number(self, items):
        return ("number", int(items[0]))

    def string(self, items):
        return ("string", str(items[0])[2:-1])

    def array(self, items):
        return ("array", list(items))


def parse_text(text):
    """Parse config text, raise SyntaxError on bad input."""
    parser = Lark(GRAMMAR, parser="lalr",
                  transformer=ConfigTransformer())
    try:
        return parser.parse(text)
    except UnexpectedInput as exc:
        raise SyntaxError(
            f"line {exc.line}, column {exc.column}"
        ) from exc


def evaluate(statements):
    """Return (constants, evaluations); raise on undefined."""
    constants = {}
    evaluations = []
    for stmt in statements:
        if stmt[0] == "decl":
            constants[stmt[1]] = stmt[2]
        elif stmt[0] == "eval":
            if stmt[1] not in constants:
                raise ValueError(f"Undefined: {stmt[1]}")
            evaluations.append((stmt[1], constants[stmt[1]]))
    return constants, evaluations


def value_to_xml(value, indent):
    """Convert value tuple to XML string."""
    pad = " " * indent
    if value[0] == "number":
        return f"{pad}<number>{value[1]}</number>"
    if value[0] == "string":
        return f"{pad}<string>{escape(value[1])}</string>"
    inner = "\n".join(
        value_to_xml(v, indent + 2) for v in value[1]
    )
    if inner:
        return f"{pad}<array>\n{inner}\n{pad}</array>"
    return f"{pad}<array/>"


def to_xml(constants, evaluations):
    """Build final XML document."""
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             "<config>"]
    for name, value in constants.items():
        lines.append(f"  <constant name={quoteattr(name)}>")
        lines.append(value_to_xml(value, 4))
        lines.append("  </constant>")
    for name, value in evaluations:
        lines.append(f"  <evaluation name={quoteattr(name)}>")
        lines.append(value_to_xml(value, 4))
        lines.append("  </evaluation>")
    lines.append("</config>")
    return "\n".join(lines)


def main():
    """CLI entry point."""
    parser = argparse.ArgumentParser()
    parser.add_argument("-i", "--input", required=True)
    args = parser.parse_args()
    try:
        text = Path(args.input).read_text(encoding="utf-8")
        xml = to_xml(*evaluate(parse_text(text)))
    except (OSError, SyntaxError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    print(xml)
    return 0


if __name__ == "__main__":
    sys.exit(main())
