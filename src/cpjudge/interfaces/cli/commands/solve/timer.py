import time

from .....infra.storage.meta import read_meta
from .....infra.storage.paths import find_problem
from .....infra.storage.status import load_status
from .....judging.timer.session import (active_seconds, pause_session, resume_session, start_session,
                                         stop_session)
from ...printer.solve_report import STAGE_LABEL
from ...term import bold, dim, fmt_dur, green, yellow


def cmd_start(args):
    pdir = find_problem()
    started, sess = start_session(pdir, args.restart)
    if not started:
        print(f"timer already running: {fmt_dur(active_seconds(sess))}"
              + (yellow(" (paused)") if sess.get("paused_at") else "")
              + dim("  (use --restart to reset it)"))
        return 0
    meta = read_meta(pdir)
    print(green(f"timer started for {meta.get('title', pdir.name)}.") + dim(
        " It stops on your first AC `judge submit`. `judge pause` / `judge resume` for breaks."))
    return 0


def cmd_pause(args):
    changed, sess = pause_session(find_problem())
    print(f"paused at {fmt_dur(active_seconds(sess))}" if changed else "already paused")
    return 0


def cmd_resume(args):
    changed, sess = resume_session(find_problem())
    print(f"resumed at {fmt_dur(active_seconds(sess))}" if changed else "not paused")
    return 0


def cmd_status(args):
    st = load_status(find_problem())
    sess = st.get("session")
    if sess:
        ev = sess.get("events", [])
        subs = sum(1 for e in ev if e["kind"] == "submit")
        last = ev[-1] if ev else None
        print(f"timer {bold(fmt_dur(active_seconds(sess)))}" + (yellow(" (paused)") if sess.get("paused_at") else "")
              + f", {subs} submissions, {len(ev) - subs} test runs"
              + (f", last: {last['verdict']} on {STAGE_LABEL.get(last['stage'], last['stage'])}" if last else ""))
    else:
        print("no timer running" + dim("  (`judge start`)"))
    for i, h in enumerate(st.get("history", []), 1):
        subs = sum(1 for e in h.get("events", []) if e["kind"] == "submit")
        when = time.strftime("%Y-%m-%d", time.localtime(h["finished_at"]))
        print(dim(f"  solve #{i} {when}: {fmt_dur(h['active'])}, {subs} submissions, {h['lang']}"))
    return 0


def cmd_stop(args):
    sess = stop_session(find_problem())
    print(f"timer discarded at {fmt_dur(active_seconds(sess))}")
    return 0


def register(sub):
    p = sub.add_parser("start", help="start the solve timer (report printed on AC)")
    p.add_argument("--restart", action="store_true", help="reset a running timer")
    p.set_defaults(fn=cmd_start, syncs=True)

    for name, fn, h in (("pause", cmd_pause, "pause the timer"), ("resume", cmd_resume, "resume the timer"),
                        ("status", cmd_status, "show the timer and past solve times"),
                        ("stop", cmd_stop, "discard the running timer")):
        p = sub.add_parser(name, help=h)
        p.set_defaults(fn=fn, syncs=True)
