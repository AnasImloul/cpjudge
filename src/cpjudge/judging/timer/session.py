import time

from ...core.errors import JudgeError
from ...infra.storage.status import load_status, save_status


def active_seconds(sess, now=None):
    now = now or time.time()
    paused = sess.get("paused_total", 0.0)
    if sess.get("paused_at"):
        paused += now - sess["paused_at"]
    return now - sess["started"] - paused


def start_session(pdir, restart=False):
    """Returns (started, session). An existing session is kept unless restart."""
    st = load_status(pdir)
    if st.get("session") and not restart:
        return False, st["session"]
    st["session"] = {"started": time.time(), "paused_total": 0.0, "paused_at": None,
                     "events": [], "milestones": {}}
    save_status(pdir, st)
    return True, st["session"]


def _current(pdir):
    st = load_status(pdir)
    if not st.get("session"):
        raise JudgeError("no timer running (start one with `judge start`)")
    return st, st["session"]


def pause_session(pdir):
    """Returns (changed, session)."""
    st, sess = _current(pdir)
    if sess.get("paused_at"):
        return False, sess
    sess["paused_at"] = time.time()
    save_status(pdir, st)
    return True, sess


def resume_session(pdir):
    """Returns (changed, session)."""
    st, sess = _current(pdir)
    if not sess.get("paused_at"):
        return False, sess
    sess["paused_total"] = sess.get("paused_total", 0.0) + time.time() - sess["paused_at"]
    sess["paused_at"] = None
    save_status(pdir, st)
    return True, sess


def stop_session(pdir):
    """Discard the running session and return it."""
    st, sess = _current(pdir)
    st.pop("session")
    save_status(pdir, st)
    return sess
