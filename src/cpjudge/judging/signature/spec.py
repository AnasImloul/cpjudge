"""io.toml: how a problem's stdin maps to function parameters, and how the return value is printed.

    function = "min_kings"
    cases = true            # optional: the first line is t, then t cases in the layout below, each
                            # passed to the function separately and printed one after another

    [[input]]
    names = ["n", "q"]      # one line of values
    type = "int"
    param = false           # read (e.g. used as a count) but not passed to the function

    [[input]]
    name = "grid"
    type = "str[]"
    lines = 3               # one value per line; a number or an earlier int name

    [output]
    type = "int[]"          # sep = "lines" (default) or "space"

Input types: int, float, str (scalars on one line), int[], float[], str[] (one per line with
`lines`, else all tokens of one line), int[][], float[][], str[][] (rows of tokens, `lines` required)
and text (the rest of stdin verbatim, last part only, not with cases).
  counted = true    on a one-line list or on rows: the line starts with its own length, which is dropped
                    ("n a1 ... an", adjacency lines "k v1 ... vk")
  types = [...]     beside `names`, one scalar type per name: mixed values on one line ("bob 3"), or with
                    `lines`, one list per name read column-wise ("+ 5" / "? 3" -> ops: str[], vals: int[])
Output types add bool (printed as `true`/`false`, default "true"/"false") and the list and rows types;
`count = true` on a list or rows output prints its length on a line first. Anything irregular can be
returned as str[], one string per output line."""
import re
import tomllib
from dataclasses import dataclass, field

from ...core.errors import JudgeError

SCALARS = {"int", "float", "str"}
LISTS = {"int[]", "float[]", "str[]"}
ROWS = {"int[][]", "float[][]", "str[][]"}
OUTPUTS = SCALARS | LISTS | ROWS | {"bool"}
IDENT = re.compile(r"[a-z][a-z0-9_]*")


@dataclass
class Part:
    names: list
    type: str
    lines: object = None
    param: bool = True
    types: list = None
    counted: bool = False

    @property
    def kind(self):
        """scalars | mixed | columns | tokens | column | rows | text: the layout the harnesses implement."""
        if self.types:
            return "columns" if self.lines is not None else "mixed"
        if self.type == "text":
            return "text"
        if self.type in SCALARS:
            return "scalars"
        if self.type in ROWS:
            return "rows"
        return "column" if self.lines is not None else "tokens"

    @property
    def elem(self):
        return self.type.replace("[]", "")


@dataclass
class Output:
    type: str
    sep: str = "lines"
    true: str = "true"
    false: str = "false"
    precision: int = 10
    count: bool = False

    @property
    def elem(self):
        return self.type.replace("[]", "")


@dataclass
class Spec:
    function: str
    parts: list
    output: Output
    params: list = field(default_factory=list)
    cases: bool = False

    def to_json(self):
        return {"function": self.function, "output": vars(self.output), "cases": self.cases,
                "parts": [{"names": p.names, "type": p.type, "lines": p.lines, "param": p.param, "kind": p.kind,
                           "types": p.types, "counted": p.counted} for p in self.parts]}


def load_spec(pdir):
    """The problem's Spec, or None if it has no io.toml."""
    f = pdir / "io.toml"
    if not f.exists():
        return None
    try:
        data = tomllib.loads(f.read_text())
    except tomllib.TOMLDecodeError as e:
        raise JudgeError(f"io.toml: {e}")
    return parse_spec(data)


def parse_spec(data):
    def bad(msg):
        raise JudgeError(f"io.toml: {msg}")

    function = data.get("function", "")
    if not IDENT.fullmatch(function):
        bad("`function` must be a snake_case name")
    cases = data.get("cases", False)
    if not isinstance(cases, bool):
        bad("`cases` must be true or false")
    parts, ints, seen = [], set(), set()
    for k, raw in enumerate(data.get("input", []), 1):
        names = raw.get("names") or ([raw["name"]] if "name" in raw else [])
        types = raw.get("types")
        part = Part(names, raw.get("type", "mixed" if types else ""), raw.get("lines"), raw.get("param", True),
                    types, raw.get("counted", False))
        if not names or any(not IDENT.fullmatch(n) or n in seen for n in names):
            bad(f"input {k}: names must be new snake_case identifiers")
        if types is not None:
            if not isinstance(types, list) or len(types) != len(names) or any(x not in SCALARS for x in types):
                bad(f"input {k}: `types` needs one of int, float, str per name")
        elif part.type not in SCALARS | LISTS | ROWS | {"text"}:
            bad(f"input {k}: unknown type {part.type!r}")
        elif len(names) > 1 and part.type not in SCALARS:
            bad(f"input {k}: only scalar types can list several names")
        if part.counted and part.kind not in ("tokens", "rows"):
            bad(f"input {k}: `counted` applies to a one-line list or to rows")
        if part.kind == "rows" and part.lines is None:
            bad(f"input {k}: {part.type} needs `lines`")
        if isinstance(part.lines, str) and part.lines not in ints:
            bad(f"input {k}: lines = {part.lines!r} must name an earlier int")
        if part.type == "text" and k != len(data.get("input", [])):
            bad("a text input must be the last part")
        if part.type == "text" and cases:
            bad("a text input reads the rest of stdin, so it can't be used with cases = true")
        seen.update(names)
        ints.update(n for n, x in zip(names, types or [part.type] * len(names)) if x == "int" and part.lines is None)
        parts.append(part)
    out = data.get("output", {})
    if out.get("type") not in OUTPUTS:
        bad(f"unknown output type {out.get('type')!r}")
    output = Output(**{k: v for k, v in out.items() if k in ("type", "sep", "true", "false", "precision", "count")})
    if output.count and output.type not in LISTS | ROWS:
        bad("`count` applies to list and rows outputs")
    params = [param for p in parts if p.param for param in part_params(p)]
    return Spec(function, parts, output, params, cases)


def part_params(p):
    """(name, type) for each function parameter a part provides."""
    if p.kind == "mixed":
        return list(zip(p.names, p.types))
    if p.kind == "columns":
        return [(n, f"{x}[]") for n, x in zip(p.names, p.types)]
    return [(n, p.elem if p.type in SCALARS else p.type) for n in p.names]


def camel(name):
    head, *rest = name.split("_")
    return head + "".join(w[:1].upper() + w[1:] for w in rest)
