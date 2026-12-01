import re

from ....core.errors import JudgeError
from ....infra.langs.registry import load_langs
from ....infra.storage.sealed import judge_session
from ....judging.cases.mytests import add_mytest
from .text import normalize_input, text

NAME = r"[A-Za-z0-9_-]{1,40}"


def checked_name(name):
    if name and not re.fullmatch(NAME, name):
        raise JudgeError("test names may only use letters, digits, '-' and '_' (max 40)")
    return name or None


def add(ctx, params):
    name = checked_name(params.get("name"))
    pdir = ctx.problem(params).pdir
    with ctx.lock, judge_session():
        dest, out = add_mytest(pdir, load_langs(), normalize_input(params["input"]), name,
                               bool(params.get("force")))
    return {"name": f"my-{dest.stem}", "stem": dest.stem, "expected": text(out)}


def delete(ctx, params):
    stem = checked_name(params["stem"])
    if not stem:
        raise JudgeError("missing test name")
    for ext in (".in", ".out"):
        (ctx.problem(params).pdir / "mytests" / f"{stem}{ext}").unlink(missing_ok=True)
    return {"ok": True}
