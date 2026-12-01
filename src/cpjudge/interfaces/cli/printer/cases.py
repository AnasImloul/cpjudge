from ....judging.engine.verdict import iter_group
from ..term import bold, cyan, dim, green, truncate, verdict_str


def failure_message(verdict, r, msg):
    if verdict == "RE":
        err = r.err.decode(errors="replace").strip()
        return msg + ("\n" + truncate(err, 2000) if err else "")
    return msg


def print_failure(test, verdict, r, msg, show_io):
    print(f"\n{verdict_str(verdict)} on {bold(test.name)}: {failure_message(verdict, r, msg)}")
    if not show_io:
        print(dim("  (load test; input too large to display)"))
        return
    inp = test.inp.read_text()
    print(cyan("--- input ---"))
    print(truncate(inp.rstrip("\n"), 2000))
    if verdict == "WA":
        print(cyan("--- expected ---"))
        print(truncate(test.exp.read_text().rstrip("\n"), 2000))
        print(cyan("--- your output ---"))
        print(truncate(r.out.decode(errors="replace").rstrip("\n"), 2000))
    if r.err and verdict != "RE":
        print(cyan("--- stderr ---"))
        print(truncate(r.err.decode(errors="replace").rstrip("\n"), 1000))


def print_case(t, v, r, msg, timeout, show_io):
    if v == "AC":
        print(f"  {verdict_str('AC')}  {t.name:<14} {r.elapsed * 1000:8.0f} ms")
        return
    shown = f"{r.elapsed * 1000:8.0f} ms" if v != "TLE" else f"  >{timeout:.2f} s"
    print(f"  {verdict_str(v):<3} {t.name:<14} {shown}")
    print_failure(t, v, r, msg, show_io)


def run_group(prog, checker, tests, timeout, label, show_io, retry_tle=False, stop_on_fail=True):
    """Judge and print a group of tests. Returns (all_passed, max_time, failed_verdict)."""
    max_t = 0.0
    passed = 0
    for t, v, r, msg in iter_group(prog, checker, tests, timeout, retry_tle, stop_on_fail):
        print_case(t, v, r, msg, timeout, show_io)
        if v == "AC":
            passed += 1
            max_t = max(max_t, r.elapsed)
        elif stop_on_fail:
            print(f"\n{label}: {passed}/{len(tests)} passed before the first failure")
            return False, max_t, v
    print(f"{label}: {green(f'{passed}/{len(tests)} passed')}")
    return passed == len(tests), max_t, None
