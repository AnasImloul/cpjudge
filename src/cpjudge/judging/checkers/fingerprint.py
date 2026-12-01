"""What the server compares for imported problems: a hash of the output normalized the way the problem's
checker reads it, so any output the local checker would accept hashes the same as the expected one."""
import hashlib

from ...core.errors import JudgeError
from .text import norm_lines

NORMALIZE = {
    "exact": lambda t: "\n".join(norm_lines(t)),
    "tokens": lambda t: " ".join(t.split()),
    "lines-unordered": lambda t: "\n".join(sorted(ln for ln in norm_lines(t) if ln)),
}
ALIASES = {"unordered": "lines-unordered"}


def server_checker(mode):
    """The checker name the server knows, or JudgeError if it can't judge this checker."""
    mode = ALIASES.get(mode, mode)
    if mode in NORMALIZE or mode == "float" or mode.startswith("float:"):
        return mode
    raise JudgeError(f"checker '{mode}' can't be judged by the server (custom checkers stay local for now)")


def fingerprint(mode, text):
    """SHA-256 of the normalized output, or None for float checkers (the server compares the text itself)."""
    mode = server_checker(mode)
    if mode.startswith("float"):
        return None
    return hashlib.sha256(NORMALIZE[mode](text).encode()).hexdigest()
