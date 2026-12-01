from ...core.errors import JudgeError
from .custom import make_custom_checker
from .floating import make_float_checker
from .text import check_exact, check_tokens, check_unordered

FIXED = {
    "exact": check_exact,
    "tokens": check_tokens,
    "lines-unordered": check_unordered,
    "unordered": check_unordered,
}


def get_checker(pdir, meta, langs):
    """The checker named by problem.toml: a function (input, expected, actual) -> (ok, message)."""
    mode = meta.get("checker", "exact")
    if mode in FIXED:
        return FIXED[mode]
    if mode.startswith("float"):
        eps = float(mode.split(":", 1)[1]) if ":" in mode else 1e-6
        return make_float_checker(eps)
    if mode == "custom":
        return make_custom_checker(pdir, langs)
    raise JudgeError(f"unknown checker '{mode}' in problem.toml")
