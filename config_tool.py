from lark import Lark, Transformer, v_args
import argparse
import yaml
import sys

# ---------------- GRAMMAR ----------------

grammar = r"""
start: statement*

statement: value "->" NAME ";"   -> const_decl
         | value                  -> expr

?value: dict
      | NUMBER                    -> number
      | "|" NAME "|"              -> const_ref

dict: "@{" pair* "}"

pair: NAME "=" value ";"

NAME: /[_a-zA-Z]+/
NUMBER: /\d+(\.\d+)?/

%import common.WS
%ignore WS
"""

# ---------------- TRANSFORMER ----------------

@v_args(inline=True)
class ConfigTransformer(Transformer):
    def __init__(self):
        self.constants = {}

    def start(self, *statements):
        # результат всей программы — последнее выражение
        if not statements:
            return {}
        return statements[-1]

    def number(self, token):
        return float(token)

    def dict(self, *pairs):
        result = {}
        for k, v in pairs:
            result[k] = v
        return result

    def pair(self, name, value):
        return str(name), value

    def const_decl(self, value, name):
        self.constants[str(name)] = value
        return value

    def const_ref(self, name):
        name = str(name)
        if name not in self.constants:
            raise SyntaxError(f"Неизвестная константа {name}")
        return self.constants[name]

    def expr(self, value):
        return value

# ---------------- CLI ----------------

def main():
    parser = argparse.ArgumentParser(description="Educational configuration language tool")
    parser.add_argument("--input", required=True, help="Input config file")
    parser.add_argument("--output", required=True, help="Output YAML file")
    args = parser.parse_args()

    try:
        with open(args.input, "r", encoding="utf-8") as f:
            text = f.read()

        parser_lark = Lark(grammar, start="start")
        tree = parser_lark.parse(text)

        transformer = ConfigTransformer()
        result = transformer.transform(tree)

        with open(args.output, "w", encoding="utf-8") as f:
            yaml.dump(result, f, allow_unicode=True)

    except Exception as e:
        print(f"Синтаксическая ошибка: {e}")
        sys.exit(1)

# ---------------- ENTRY POINT ----------------

if __name__ == "__main__":
    main()

#python config_tool.py --input config.txt --output result.yaml