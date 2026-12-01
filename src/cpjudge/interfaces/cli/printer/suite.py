from ....infra.storage.status import load_status
from ....judging.timer.session import active_seconds
from ..term import bold, cyan, dim, fmt_dur, green, red, verdict_str, yellow
from .cases import print_case
from .solve_report import print_report


def print_header(pdir, meta, sol, prog):
    sess = load_status(pdir).get("session")
    timer = ""
    if sess:
        n = len(sess.get("events", [])) + 1
        timer = dim(f"  timer {fmt_dur(active_seconds(sess))}, run #{n}") + (yellow(" (paused)") if sess.get("paused_at") else "")
    print(bold(f"{meta.get('title', pdir.name)}") + dim(f"  [{sol.name}, {prog.lang}]") + timer)


def print_issue(ev):
    if ev["kind"] == "invalid":
        print(f"  {red('INVALID')} mytests/{ev['file']}: {ev['msg'] or 'rejected by validator'}  {dim('(skipped)')}")
    else:
        print(f"  {yellow('note')}: your mytests/{ev['file']} disagrees with the judge ({ev['msg']}); "
              f"using the judge's answer")


def print_event(ev):
    kind = ev["type"]
    if kind == "issue":
        print_issue(ev)
    elif kind == "group":
        print(cyan(ev["header"]))
    elif kind == "case":
        print_case(ev["test"], ev["verdict"], ev["result"], ev["msg"], ev["timeout"], ev["show_io"])
    elif kind == "group_end":
        passed, total = ev["passed"], ev["total"]
        if passed == total:
            print(f"{ev['label']}: {green(f'{passed}/{total} passed')}")
        else:
            print(f"\n{ev['label']}: {passed}/{total} passed before the first failure")


def print_suite(events, meta, submit):
    """Print run_suite events and the final verdict. Returns the exit code."""
    for ev in events:
        if ev["type"] == "done":
            return print_verdict(ev, meta, submit)
        print_event(ev)


def print_verdict(done, meta, submit):
    if not submit:
        if done["ok"]:
            print(dim("run `judge submit` to also check speed on the load tests"))
        return 0 if done["ok"] else 1
    if not done["ok"]:
        print("\n" + bold("Verdict: ") + verdict_str(done["verdict"]) + (" on load tests" if done["stage"] == "load" else ""))
        return 1
    extra = ""
    if done["max_t"] is not None:
        ref = meta.get("ref_time")
        extra = f"  slowest load test {done['max_t']:.3f}s / limit {float(meta.get('time_limit', 2.0)):.2f}s"
        if ref:
            extra += f"  (judge ref: {float(ref):.3f}s, {meta.get('ref_lang', 'python')})"
    print("\n" + bold("Verdict: ") + verdict_str("AC") + extra)
    if done["fin"]:
        print_report(meta, done["fin"], done["st"])
    elif not done["st"].get("history"):
        print(dim("tip: `judge start` before you begin next time to get a timed report"))
    return 0
