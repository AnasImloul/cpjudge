import time

from ...infra.storage.status import load_status, save_status
from ..reveal.unlock import sign_solved
from .session import active_seconds


def count_loc(path):
    try:
        return sum(1 for ln in path.read_text(errors="replace").splitlines() if ln.strip())
    except OSError:
        return 0


def record_attempt(pdir, kind, verdict, stage, lang, sol, max_t=None, limit=None, ref_t=None):
    """Log a test/submit run. Returns (finished_session_or_None, status)."""
    st = load_status(pdir)
    now = time.time()
    if kind == "submit":
        st["attempts"] = st.get("attempts", 0) + 1
        st["last"] = verdict
        st["last_lang"] = lang
        st["last_at"] = time.strftime("%Y-%m-%d %H:%M")
        if verdict == "AC":
            st["solved"] = True
            st["solved_langs"] = sorted(set(st.get("solved_langs", [])) | {lang})
            sign_solved(st, pdir)
    sess = st.get("session")
    finished = None
    if sess:
        t = active_seconds(sess, now)
        sess.setdefault("events", []).append(
            {"at": round(t, 1), "kind": kind, "verdict": verdict, "stage": stage, "lang": lang})
        ms = sess.setdefault("milestones", {})
        if stage != "samples" or verdict == "AC":
            ms.setdefault("samples", round(t, 1))
        if stage == "load" or verdict == "AC":
            ms.setdefault("correct", round(t, 1))
        if kind == "submit" and verdict == "AC":
            finished = dict(sess, finished_at=now, active=round(t, 1), lang=lang, sol=sol.name,
                            loc=count_loc(sol), slowest=max_t, limit=limit, ref_time=ref_t)
            finished.pop("paused_at", None)
            st.setdefault("history", []).append(finished)
            st.pop("session")
    save_status(pdir, st)
    return finished, st
