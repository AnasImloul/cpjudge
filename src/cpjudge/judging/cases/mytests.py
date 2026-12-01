from ...core.errors import InvalidInputError, JudgeError
from ...infra.storage.paths import is_remote
from ..checkers.registry import get_checker
from .reference import cached_output, compile_ref, produce_output
from .test import Test
from .validator import get_validator, run_validator


def prepare_mytests(pdir, meta, langs, check_user_outputs=True):
    """Validate mytests/*.in and compute expected outputs with ref.

    Returns (tests, issues). Each issue is a dict: kind "invalid" (input skipped) or
    "disagree" (the user's .out differs from ref, ref wins), plus file and msg."""
    d = pdir / "mytests"
    inputs = sorted(d.glob("*.in")) if d.exists() else []
    if not inputs:
        return [], []
    validator = get_validator(pdir, langs)
    ref = compile_ref(pdir, langs)
    checker = get_checker(pdir, meta, langs)
    tests, issues = [], []
    for f in inputs:
        data = f.read_bytes()
        ok, msg = run_validator(validator, data)
        if not ok:
            issues.append({"kind": "invalid", "file": f.name, "msg": msg})
            continue
        exp = cached_output(pdir, ref, data, f"mytests/{f.name}")
        user_exp = f.with_suffix(".out")
        if user_exp.exists() and check_user_outputs:
            agree, why = checker(data.decode(errors="replace"), exp.read_text(), user_exp.read_text())
            if not agree:
                issues.append({"kind": "disagree", "file": user_exp.name, "msg": why})
        tests.append(Test(f"my-{f.stem}", f, exp))
    return tests, issues


def next_mytest_name(d):
    n = 1
    while (d / f"t{n:02d}.in").exists():
        n += 1
    return f"t{n:02d}"


def add_mytest(pdir, langs, data, name=None, force=False):
    """Validate `data` and save it as mytests/<name>.in. Returns (path, expected output, or None for an imported
    problem, whose reference solution is on the server)."""
    ok, msg = run_validator(get_validator(pdir, langs), data)
    if not ok:
        raise InvalidInputError(msg or "rejected by validator")
    d = pdir / "mytests"
    d.mkdir(exist_ok=True)
    dest = d / f"{name or next_mytest_name(d)}.in"
    if dest.exists() and not force:
        raise JudgeError(f"mytests/{dest.name} exists (use --force)")
    dest.write_bytes(data)
    if is_remote(pdir):
        return dest, None
    out, _ = produce_output(compile_ref(pdir, langs), data, dest.name)
    return dest, out
