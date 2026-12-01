from ...infra.process.runner import describe_exit
from ...infra.storage.paths import is_remote
from ..cases.reference import cached_output, compile_ref
from ..cases.validator import get_validator, run_validator


def judge_inputs(pdir, meta, langs, prog, checker, inputs):
    """Run `prog` on ad-hoc inputs (bytes). Valid inputs are checked against ref's output.

    Yields one dict per input: verdict (AC, WA, TLE, RE or INVALID), msg, elapsed,
    output, stderr and expected (bytes, or None when the input is invalid). Imported problems have no local
    reference, so their valid inputs get verdict RAN and no expected output."""
    validator = get_validator(pdir, langs)
    ref = None if is_remote(pdir) else compile_ref(pdir, langs)
    timeout = max(float(meta.get("time_limit", 2.0)), 5.0)
    for data in inputs:
        yield judge_input(pdir, prog, checker, validator, ref, data, timeout)


def judge_input(pdir, prog, checker, validator, ref, data, timeout):
    valid, why = run_validator(validator, data)
    expected = cached_output(pdir, ref, data, "custom input").read_bytes() if valid and ref else None
    r = prog.run(data, timeout)
    if r.timed_out:
        verdict, msg = "TLE", f"exceeded {timeout:.2f}s"
    elif r.code != 0:
        verdict, msg = "RE", describe_exit(r.code)
    elif not valid:
        verdict, msg = "INVALID", why or "rejected by validator"
    elif ref is None:
        verdict, msg = "RAN", "expected outputs of imported problems stay on the server"
    else:
        ok, msg = checker(data.decode(errors="replace"), expected.decode(errors="replace"),
                          r.out.decode(errors="replace"))
        verdict = "AC" if ok else "WA"
    if not valid and verdict != "INVALID":
        msg += f" (and the input is invalid: {why or 'rejected by validator'})"
    return {"verdict": verdict, "msg": msg, "elapsed": r.elapsed, "output": r.out,
            "stderr": r.err, "expected": expected}
