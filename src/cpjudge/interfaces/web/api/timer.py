from ....core.errors import JudgeError
from ....infra.storage.status import load_status
from ....judging.timer.session import (active_seconds, pause_session, resume_session, start_session,
                                        stop_session)


def timer_state(pdir):
    st = load_status(pdir)
    sess = st.get("session")
    base = {"solved": bool(st.get("solved")), "solves": len(st.get("history", []))}
    if not sess:
        return {"running": False, **base}
    return {"running": True, "paused": bool(sess.get("paused_at")), "active": active_seconds(sess), **base}


ACTIONS = {
    "start": lambda pdir: start_session(pdir),
    "restart": lambda pdir: start_session(pdir, restart=True),
    "pause": pause_session,
    "resume": resume_session,
    "stop": stop_session,
}


def act(ctx, params):
    action = ACTIONS.get(params.get("action"))
    if action is None:
        raise JudgeError(f"unknown timer action {params.get('action')!r}")
    pdir = ctx.problem(params).pdir
    action(pdir)
    return timer_state(pdir)
