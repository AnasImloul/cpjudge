"""Block handlers: each takes (doc, line, stripped) and returns True if it consumed the block."""
import re

from .inline import wrap
from .samples_table import render_samples_table

TABLE_SEP = r"\|[\s:|-]+\|?$"
LIST_ITEM = r"(\s*)([-*+]|\d+\.)\s+(.*)"


def samples(doc, line, s):
    if not (s.startswith("<!-- samples:begin") and doc.samples):
        return False
    doc.flush()
    out = doc.out
    out.extend(render_samples_table([(a, b) for a, b, _ in doc.samples], doc.width))
    notes = [(k, n) for k, (_, _, n) in enumerate(doc.samples, 1) if n]
    if notes:
        out.append("")
        out.append("\033[1;33mNotes\033[0m")
        for k, n in notes:
            out.append("")
            out.extend(wrap(n, doc.width, indent="  ", first="  " + f"\033[1mExample {k}.\033[0m ", base=""))
    doc.skip_past("samples:end")
    return True


def comment(doc, line, s):
    if not s.startswith("<!--"):
        return False
    doc.flush()
    doc.skip_past("-->")
    return True


def fence(doc, line, s):
    if not s.startswith("```"):
        return False
    doc.flush()
    doc.i += 1
    block = []
    while doc.more() and not doc.lines[doc.i].strip().startswith("```"):
        block.append(doc.lines[doc.i])
        doc.i += 1
    doc.i += 1
    w = max([len(b) for b in block] + [0])
    for b in block:
        doc.out.append("  \033[48;5;236;97m " + b.ljust(w) + " \033[0m")
    return True


def heading(doc, line, s):
    m = re.match(r"(#{1,6})\s+(.*)", s)
    if not m:
        return False
    doc.flush()
    level, title = len(m.group(1)), m.group(2)
    if level == 1:
        doc.out.append("\033[1;97m" + title + "\033[0m")
        doc.out.append("\033[2m" + "━" * min(doc.width, max(len(title), 20)) + "\033[0m")
    elif level == 2:
        doc.gap()
        doc.out.append("\033[1;36m" + title + "\033[0m")
    else:
        doc.gap()
        doc.out.append("\033[1;33m" + title + "\033[0m")
    doc.i += 1
    return True


def rule(doc, line, s):
    if not re.match(r"(-{3,}|\*{3,})$", s):
        return False
    doc.flush()
    doc.out.append("\033[2m" + "─" * min(doc.width, 60) + "\033[0m")
    doc.i += 1
    return True


def table(doc, line, s):
    lines = doc.lines
    if not (s.startswith("|") and doc.i + 1 < len(lines) and re.match(TABLE_SEP, lines[doc.i + 1].strip())):
        return False
    doc.flush()
    rows = []
    while doc.more() and lines[doc.i].strip().startswith("|"):
        if not re.match(TABLE_SEP, lines[doc.i].strip()):
            rows.append([x.strip() for x in lines[doc.i].strip().strip("|").split("|")])
        doc.i += 1
    cols = max(len(r) for r in rows)
    ws = [max(len(r[j]) if j < len(r) else 0 for r in rows) for j in range(cols)]
    for k, r in enumerate(rows):
        cells = [(r[j] if j < len(r) else "").ljust(ws[j]) for j in range(cols)]
        doc.out.append("  " + "  ".join(f"\033[1m{x}\033[0m" if k == 0 else x for x in cells))
        if k == 0:
            doc.out.append("  " + "  ".join("\033[2m" + "─" * w + "\033[0m" for w in ws))
    return True


def list_item(doc, line, s):
    m = re.match(LIST_ITEM, line)
    if not m:
        return False
    doc.flush()
    depth = len(m.group(1)) // 2
    bullet = ("•" if m.group(2) in "-*+" else m.group(2))
    pad = "  " * (depth + 1)
    first = pad + "\033[36m" + bullet + "\033[0m "
    hang = pad + " " * (len(bullet) + 1)
    body = [m.group(3)]
    doc.i += 1
    lines = doc.lines
    while doc.more() and lines[doc.i].strip() and lines[doc.i].startswith(" ") and not re.match(r"\s*([-*+]|\d+\.)\s", lines[doc.i]):
        body.append(lines[doc.i].strip())
        doc.i += 1
    wrapped = wrap(" ".join(body), doc.width, indent=hang, first=hang)
    if wrapped:
        wrapped[0] = first + wrapped[0][len(hang):]
    doc.out.extend(wrapped)
    return True


def quote(doc, line, s):
    if not s.startswith(">"):
        return False
    doc.flush()
    q = []
    while doc.more() and doc.lines[doc.i].strip().startswith(">"):
        q.append(doc.lines[doc.i].strip().lstrip(">").strip())
        doc.i += 1
    bar = "\033[2m┃\033[0m "
    doc.out.extend(bar + x for x in wrap(" ".join(q), doc.width - 2, base="3"))
    return True


def blank(doc, line, s):
    if s:
        return False
    doc.flush()
    doc.gap()
    doc.i += 1
    return True
