"""Terminal colouring for Python source, built on the tokenizer. Other languages print as is."""
import io
import keyword
import tokenize

from . import term

BUILTINS = {"print", "range", "len", "int", "str", "list", "dict", "set", "tuple", "min", "max", "sum", "sorted",
            "enumerate", "zip", "map", "abs", "input", "open", "float", "bool", "any", "all", "reversed", "super"}


def _style(tok):
    if tok.type == tokenize.COMMENT:
        return term.dim
    if tok.type == tokenize.STRING or tok.type in getattr(tokenize, "FSTRING_TYPES", ()):
        return term.green
    if tok.type == tokenize.NUMBER:
        return term.yellow
    if tok.type == tokenize.NAME and keyword.iskeyword(tok.string):
        return term.bold
    if tok.type == tokenize.NAME and tok.string in BUILTINS:
        return term.cyan
    return None


def highlight_python(src):
    lines = src.splitlines(keepends=True)
    spans = []
    try:
        for tok in tokenize.generate_tokens(io.StringIO(src).readline):
            style = _style(tok)
            if style and tok.start[0] == tok.end[0]:
                spans.append((tok.start, tok.end, style))
    except (tokenize.TokenError, SyntaxError):
        return src
    out = list(lines)
    for (row, c0), (_, c1), style in reversed(spans):
        ln = out[row - 1]
        out[row - 1] = ln[:c0] + style(ln[c0:c1]) + ln[c1:]
    return "".join(out)


def highlight(src, name):
    return highlight_python(src) if term.USE_COLOR and name.endswith(".py") else src
