# from lark import Lark

# def create_parser() -> Lark:
#     return Lark.open(
#         "grammar.lark",
#         rel_to=__file__,
#         parser="lalr",      # Snel en strikt; waarschuwt meteen bij dubbelzinnigheden in je grammatica
#         start="start",
#     )

# if __name__ == "__main__":
#     parser = create_parser()
#     with open("test.src", "r", encoding="utf-8") as f:
#         tree = parser.parse(f.read())
#     print(tree.pretty())

from pprint import pprint
from lark import Lark
from transformer import SternTransformer, Program, resolve_constants


def create_parser() -> Lark:
    return Lark.open(
        "grammar.lark",
        rel_to=__file__,
        parser="lalr",
        start="start",
    )


def parse_file(filepath: str) -> Program:
    parser = create_parser()
    transformer = SternTransformer()
    with open(filepath, "r", encoding="utf-8") as f:
        tree = parser.parse(f.read())
    program = transformer.transform(tree)
    return resolve_constants(program)


if __name__ == "__main__":
    program = parse_file("test.src")
    pprint(program)