import re

_INLINE = re.compile(r"`([^`]+)`|\*\*(.+?)\*\*|(?<![\w*])\*([^*\s][^*]*?)\*(?![\w*])")


def segments(text, base=""):
    out, pos = [], 0
    for m in _INLINE.finditer(text):
        if m.start() > pos:
            out.append((text[pos:m.start()], base))
        if m.group(1) is not None:
            out.append((m.group(1).replace(" ", "\u00a0"), "36"))
        elif m.group(2) is not None:
            out.extend(segments(m.group(2), "1"))
        else:
            out.append((m.group(3), "3"))
        pos = m.end()
    if pos < len(text):
        out.append((text[pos:], base))
    return out


def atoms(text, base=""):
    """Split inline markdown into unbreakable (visible_len, ansi_string) atoms."""
    atoms, cur, n = [], "", 0
    for seg, st in segments(text, base):
        for part in re.split(r"([ \t]+)", seg):
            if not part:
                continue
            if part.isspace():
                if cur:
                    atoms.append((n, cur))
                    cur, n = "", 0
            else:
                part = part.replace("\u00a0", " ")
                cur += f"\033[{st}m{part}\033[0m" if st else part
                n += len(part)
    if cur:
        atoms.append((n, cur))
    return atoms


def wrap(text, width, indent="", first="", base=""):
    lines, cur, n = [], [], len(first)
    prefix = first
    for ln, w in atoms(text, base):
        if cur and n + 1 + ln > width:
            lines.append(prefix + " ".join(cur))
            prefix, cur, n = indent, [], len(indent)
        n += ln + (1 if cur else 0)
        cur.append(w)
    if cur:
        lines.append(prefix + " ".join(cur))
    return lines
