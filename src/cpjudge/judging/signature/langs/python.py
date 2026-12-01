import re

STYLE = "camel"
FULL_PROGRAM = re.compile(r"sys\.stdin|\binput\s*\(|open\(\s*0")
ENTRY = r"^\s*class\s+Solution\b"
TYPES = {"int": "int", "float": "float", "str": "str", "bool": "bool", "text": "str",
         "int[]": "list[int]", "float[]": "list[float]", "str[]": "list[str]",
         "int[][]": "list[list[int]]", "float[][]": "list[list[float]]", "str[][]": "list[list[str]]"}
PARAM = {"scalar": "${name}: ${type}", "list": "${name}: ${type}", "rows": "${name}: ${type}"}
STARTER = "class Solution:\n    def ${fn}(self, ${params}) -> ${ret}:\n        pass\n"

READ = {
    "line": "${name} = _lines[_i]; _i += 1",
    "scalars": {"int": "${names}, = map(int, _lines[_i].split()); _i += 1",
                "float": "${names}, = map(float, _lines[_i].split()); _i += 1",
                "str": "${names}, = _lines[_i].split(); _i += 1"},
    "tokens": {"int": "${name} = list(map(int, _lines[_i].split())); _i += 1",
               "float": "${name} = list(map(float, _lines[_i].split())); _i += 1",
               "str": "${name} = _lines[_i].split(); _i += 1"},
    "column": {"int": "${name} = [int(x) for x in _lines[_i:_i + ${n}]]; _i += ${n}",
               "float": "${name} = [float(x) for x in _lines[_i:_i + ${n}]]; _i += ${n}",
               "str": "${name} = _lines[_i:_i + ${n}]; _i += ${n}"},
    "rows": {"int": "${name} = [list(map(int, x.split())) for x in _lines[_i:_i + ${n}]]; _i += ${n}",
             "float": "${name} = [list(map(float, x.split())) for x in _lines[_i:_i + ${n}]]; _i += ${n}",
             "str": "${name} = [x.split() for x in _lines[_i:_i + ${n}]]; _i += ${n}"},
    "text": r'${name} = "\n".join(_lines[_i:])',
}

SPLIT = "_t${k} = _lines[_i].split(); _i += 1"
TOKEN = "_t${k}[${j}]"
CONV = {"int": "int(${s})", "float": "float(${s})", "str": "${s}"}
DECL = "${name} = ${value}"
TEMP, CELL = "_r${k}", "r[${j}]"
COLUMN = "${name} = [${conv} for r in ${rows}]"
DROP = {"tokens": "${name} = ${name}[1:]", "rows": "${name} = [r[1:] for r in ${name}]"}
COUNT = r"_w(str(len(_res))); _w('\n')"

FORMAT = {"int": "str(${v})", "float": "f'{${v}:.${p}f}'", "str": "${v}"}
RESULT, ITEM = "_res", "x"
WRITE = {
    "bool": r"_w(${t} if _res else ${f}); _w('\n')",
    "scalar": r"_w(${x}); _w('\n')",
    "lines": "_o = [${x} for x in _res]\n" r"_w('\n'.join(_o) + ('\n' if _o else ''))",
    "space": r"_w(' '.join(${x} for x in _res)); _w('\n')",
    "rows": "_o = [' '.join(${x} for x in r) for r in _res]\n" r"_w('\n'.join(_o) + ('\n' if _o else ''))",
}

CALL = "_res = Solution().${fn}(${args})"
LOOP = "_t = int(_lines[_i]); _i += 1\nfor _case in range(_t):\n    ${inner}"

HARNESS = r'''

def _judge_main():
    import sys
    _lines = sys.stdin.read().split("\n")
    _i = 0
    _w = sys.stdout.write
    ${body}


if __name__ == "__main__":
    _judge_main()
'''


def combine(user, harness, name):
    return name, user.rstrip("\n") + "\n" + harness
