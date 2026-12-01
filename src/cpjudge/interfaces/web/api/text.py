import re

ANSI = re.compile(r"\033\[[0-9;]*m")
LIMIT = 20000


def text(data, limit=LIMIT):
    """Bytes or str -> display text, truncated for the browser."""
    if data is None:
        return None
    s = data.decode(errors="replace") if isinstance(data, bytes) else data
    return s if len(s) <= limit else s[:limit] + f"\n... ({len(s) - limit} more chars)"


def strip_ansi(s):
    return ANSI.sub("", s)


def normalize_input(s):
    """Text typed in the browser -> test input bytes: Unix newlines, ending with exactly one newline."""
    s = s.replace("\r\n", "\n").rstrip("\n")
    return (s + "\n").encode() if s else b""
