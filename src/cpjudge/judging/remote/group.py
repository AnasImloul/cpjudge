from ...infra.process.runner import describe_exit
from ...infra.storage.memfile import MemFile


def run_only(prog, test, timeout):
    """Run one test without checking it. Returns (verdict or None, result, message): TLE and RE are decided here."""
    r = prog.run(test.inp.read_bytes(), timeout)
    if r.timed_out:
        return "TLE", r, f"exceeded {timeout:.2f}s"
    if r.code != 0:
        return "RE", r, describe_exit(r.code)
    return None, r, ""


def iter_remote_group(prog, checker, tests, timeout, verifier, group, retry_tle=False):
    """Like verdict.iter_group for an imported problem: run the group locally (stopping at a timeout or crash),
    then let the server check the outputs in one request. Yields (test, verdict, result, message), stopping at
    the first failure; a wrong answer carries the expected output the server sent for that test."""
    ran = []
    for t in tests:
        v, r, msg = run_only(prog, t, timeout)
        if v == "TLE" and retry_tle:
            v, r, msg = run_only(prog, t, timeout)
        ran.append((t, v, r, msg))
        if v:
            break
    outputs = [(t.name, r.out.decode(errors="replace")) for t, v, r, _ in ran if v is None]
    answer = verifier.check(group, outputs) if outputs else {"ok": True}
    for t, v, r, msg in ran:
        if v is None and not answer["ok"] and t.name == answer["failed"]:
            t.exp = MemFile({"expected": answer["expected"].encode()}, "expected")
            ok, msg = checker(t.inp.read_text(errors="replace"), answer["expected"], r.out.decode(errors="replace"))
            v, msg = "WA", msg if not ok else "output differs from the expected output"
        elif v is None:
            v = "AC"
        yield t, v, r, msg
        if v != "AC":
            return
