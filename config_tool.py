import argparse
import re
import yaml
import sys


class SyntaxError(Exception):
    pass


class Parser:
    def __init__(self, text: str):
        self.text = text
        self.pos = 0
        self.constants = {}

    # ------------------ ВСПОМОГАТЕЛЬНЫЕ ------------------

    def skip_ws(self):
        while self.pos < len(self.text) and self.text[self.pos].isspace():
            self.pos += 1

    def error(self, message):
        raise SyntaxError(f"{message} (позиция {self.pos})")

    # ------------------ ПАРСИНГ ------------------

    def parse_number(self):
        m = re.match(r"\d+\.\d*", self.text[self.pos:])
        if not m:
            self.error("Ожидалось число")
        value = float(m.group())
        self.pos += len(m.group())
        return value

    def parse_name(self):
        m = re.match(r"[_a-zA-Z]+", self.text[self.pos:])
        if not m:
            self.error("Ожидалось имя")
        name = m.group()
        self.pos += len(name)
        return name

    def parse_value(self):
        self.skip_ws()

        if self.text.startswith('@{', self.pos):
            return self.parse_dict()

        if self.text.startswith('|', self.pos):
            self.pos += 1
            name = self.parse_name()
            if self.pos >= len(self.text) or self.text[self.pos] != '|':
                self.error("Ожидался '|'")
            self.pos += 1
            if name not in self.constants:
                self.error(f"Неизвестная константа {name}")
            return self.constants[name]

        return self.parse_number()

    def parse_dict(self):
        result = {}
        self.pos += 2  # @{

        while True:
            self.skip_ws()

            if self.pos >= len(self.text):
                self.error("Неожиданный конец файла в словаре")

            if self.text[self.pos] == '}':
                self.pos += 1
                return result

            key = self.parse_name()
            self.skip_ws()

            if self.pos >= len(self.text) or self.text[self.pos] != '=':
                self.error("Ожидался '='")
            self.pos += 1

            value = self.parse_value()
            self.skip_ws()

            if self.pos >= len(self.text) or self.text[self.pos] != ';':
                self.error("Ожидался ';'")
            self.pos += 1

            result[key] = value

    # ------------------ ИНСТРУКЦИИ ------------------

    def parse_statement(self):
        self.skip_ws()
        value = self.parse_value()
        self.skip_ws()

        if self.text.startswith('->', self.pos):
            self.pos += 2
            self.skip_ws()
            name = self.parse_name()
            if self.pos >= len(self.text) or self.text[self.pos] != ';':
                self.error("Ожидался ';' после объявления константы")
            self.pos += 1
            self.constants[name] = value
            return None

        return value

    def parse(self):
        result = None
        while self.pos < len(self.text):
            stmt = self.parse_statement()
            if stmt is not None:
                result = stmt
            self.skip_ws()
        return result


# ------------------ CLI ------------------

def main():
    parser = argparse.ArgumentParser(
        description="Инструмент трансляции учебного конфигурационного языка в YAML"
    )
    parser.add_argument('--input', required=True, help='Входной файл')
    parser.add_argument('--output', required=True, help='Выходной YAML-файл')
    args = parser.parse_args()

    try:
        with open(args.input, 'r', encoding='utf-8') as f:
            text = f.read()

        parser = Parser(text)
        data = parser.parse()

        with open(args.output, 'w', encoding='utf-8') as f:
            yaml.dump(data, f, allow_unicode=True)

    except SyntaxError as e:
        print(f"Синтаксическая ошибка: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()

#python config_tool.py --input config.txt --output result.yaml

