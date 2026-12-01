from ...core.errors import JudgeError
from ...infra.process.runner import describe_exit


def judge_one(prog, checker, test, timeout):
    """Run one test. Returns (verdict, result, message); on RE the stderr stays in result.err."""
    inp = test.inp.read_bytes()
    exp_path = test.exp
    if not exp_path.exists():
        raise JudgeError(f"{exp_path.name} missing. The problem isn't built (author: run `judge build`).")
    r = prog.run(inp, timeout)
    if r.timed_out:
        return "TLE", r, f"exceeded {timeout:.2f}s"
    if r.code != 0:
        return "RE", r, describe_exit(r.code)
    ok, msg = checker(inp.decode(errors="replace"), exp_path.read_text(),
                      r.out.decode(errors="replace"))
    return ("AC" if ok else "WA"), r, msg


def iter_group(prog, checker, tests, timeout, retry_tle=False, stop_on_fail=True):
    """Yields (test, verdict, result, message) per test."""
    for t in tests:
        v, r, msg = judge_one(prog, checker, t, timeout)
        if v == "TLE" and retry_tle:
            v, r, msg = judge_one(prog, checker, t, timeout)
        yield t, v, r, msg
        if v != "AC" and stop_on_fail:
            return
