from ...core.errors import JudgeError
from ...infra.storage.paths import list_tests
from ..cases.mytests import prepare_mytests
from ..cases.test import sample_tests, tests_from
from ..timer.attempts import record_attempt
from .verdict import iter_group


def stages(pdir, meta, langs, submit):
    """[(key, header, label, get_tests, timeout)] in judging order. get_tests -> (tests, issues)."""
    limit = float(meta.get("time_limit", 2.0))
    hidden = tests_from(list_tests(pdir, "correct"))
    if not hidden:
        raise JudgeError("no tests. The problem isn't built (author: run `judge build`).")
    slow_ok = max(limit, 5.0)
    out = [("samples", "samples", "samples", lambda: (sample_tests(pdir), []), slow_ok),
           ("mytests", "your tests (mytests/)", "your tests (mytests/)",
            lambda: prepare_mytests(pdir, meta, langs), slow_ok),
           ("hidden", "hidden correctness", "hidden correctness", lambda: (hidden, []), slow_ok)]
    if submit:
        out.append(("load", f"load (time limit {limit:.2f}s)", "load",
                    lambda: (tests_from(list_tests(pdir, "load")), []), limit))
    return out


def run_suite(pdir, meta, langs, prog, checker, sol, submit):
    """Judge `sol` like `judge test` / `judge submit`, yielding events, and record the attempt.

    Events (dicts with "type"): issue, group, case (one per test run), group_end, and a final done.
    Raises JudgeError up front (before any event) if the problem isn't built."""
    return _events(pdir, meta, prog, checker, sol, submit, stages(pdir, meta, langs, submit))


def _events(pdir, meta, prog, checker, sol, submit, plan):
    kind = "submit" if submit else "test"
    max_t = None
    for key, header, label, get, timeout in plan:
        tests, issues = get()
        for issue in issues:
            yield {"type": "issue", **issue}
        if not tests:
            continue
        load = key == "load"
        yield {"type": "group", "key": key, "header": header, "label": label, "total": len(tests)}
        passed = 0
        for t, v, r, msg in iter_group(prog, checker, tests, timeout, retry_tle=load):
            yield {"type": "case", "group": key, "test": t, "verdict": v, "result": r, "msg": msg,
                   "timeout": timeout, "show_io": not load}
            if v == "AC":
                passed += 1
                if load:
                    max_t = max(max_t or 0.0, r.elapsed)
        yield {"type": "group_end", "key": key, "label": label, "passed": passed, "total": len(tests)}
        if passed < len(tests):
            _, st = record_attempt(pdir, kind, v, key, prog.lang, sol)
            yield {"type": "done", "ok": False, "verdict": v, "stage": key, "max_t": None, "fin": None, "st": st}
            return
    yield finish(pdir, meta, prog, sol, submit, max_t)


def finish(pdir, meta, prog, sol, submit, max_t):
    if submit:
        ref = meta.get("ref_time")
        limit = float(meta.get("time_limit", 2.0))
        fin, st = record_attempt(pdir, "submit", "AC", "load", prog.lang, sol,
                                 max_t, limit, float(ref) if ref else None)
    else:
        fin, st = record_attempt(pdir, "test", "AC", "hidden", prog.lang, sol)
    return {"type": "done", "ok": True, "verdict": "AC", "stage": "load" if submit else "hidden",
            "max_t": max_t, "fin": fin, "st": st}
