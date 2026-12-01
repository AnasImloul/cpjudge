from collections import Counter


def norm_lines(text):
    lines = [ln.rstrip() for ln in text.replace("\r\n", "\n").split("\n")]
    while lines and lines[-1] == "":
        lines.pop()
    return lines


def show_line(s, limit=200):
    return repr(s if len(s) <= limit else s[:limit] + "...")


def check_exact(inp, exp, got):
    e, g = norm_lines(exp), norm_lines(got)
    if e == g:
        return True, ""
    for i in range(min(len(e), len(g))):
        if e[i] != g[i]:
            return False, f"line {i + 1}: expected {show_line(e[i])}, got {show_line(g[i])}"
    return False, f"expected {len(e)} lines, got {len(g)}"


def check_tokens(inp, exp, got):
    e, g = exp.split(), got.split()
    if e == g:
        return True, ""
    for i in range(min(len(e), len(g))):
        if e[i] != g[i]:
            return False, f"token {i + 1}: expected {show_line(e[i])}, got {show_line(g[i])}"
    return False, f"expected {len(e)} tokens, got {len(g)}"


def check_unordered(inp, exp, got):
    e = sorted(ln for ln in norm_lines(exp) if ln)
    g = sorted(ln for ln in norm_lines(got) if ln)
    if e == g:
        return True, ""
    ce, cg = Counter(e), Counter(g)
    missing = list((ce - cg).elements())
    extra = list((cg - ce).elements())
    parts = [f"expected {len(e)} lines (any order), got {len(g)}"]
    if missing:
        parts.append(f"missing {len(missing)}: " + ", ".join(show_line(x, 60) for x in missing[:5]))
    if extra:
        parts.append(f"unexpected {len(extra)}: " + ", ".join(show_line(x, 60) for x in extra[:5]))
    return False, "; ".join(parts)
