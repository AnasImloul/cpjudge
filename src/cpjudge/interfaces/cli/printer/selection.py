from ....judging.engine.verdict import judge_one
from ..term import bold, cyan, dim, truncate, verdict_str
from .cases import print_failure


def list_cases(groups):
    for group, tests in groups:
        if not tests:
            continue
        print(cyan(f"{group} ({len(tests)})"))
        line = " "
        for t in tests:
            if len(line) + len(t.name) > 96:
                print(line)
                line = " "
            line += " " + t.name
        print(line)
    print(dim("run one with `judge test -c <name>` (globs work: -c 'r00*'; s3 or 3 = sample-3)"))


def run_cases(prog, checker, picked, limit):
    """Run hand-picked cases with full I/O shown. Returns the exit code."""
    passed = 0
    for group, t in picked:
        timeout = limit if group == "load" else max(limit, 5.0)
        v, r, msg = judge_one(prog, checker, t, timeout)
        shown = f"{r.elapsed * 1000:.0f} ms" if v != "TLE" else f">{timeout:.2f} s"
        print(f"{verdict_str(v)}  {bold(t.name)}  {dim(group)}  {shown}" + (dim(f"  (limit {limit:.2f}s)") if group == "load" else ""))
        if v != "AC":
            print_failure(t, v, r, msg, show_io=group != "load")
        elif group != "load":
            print_io(t, r)
        passed += v == "AC"
        if len(picked) > 1:
            print()
    if len(picked) > 1:
        print(f"{passed}/{len(picked)} passed")
    return 0 if passed == len(picked) else 1


def print_io(t, r):
    print(cyan("--- input ---"))
    print(truncate(t.inp.read_text().rstrip("\n"), 2000))
    print(cyan("--- your output ---"))
    print(truncate(r.out.decode(errors="replace").rstrip("\n"), 2000))
    if r.err:
        print(cyan("--- stderr ---"))
        print(truncate(r.err.decode(errors="replace").rstrip("\n"), 2000))
