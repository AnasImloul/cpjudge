"""Merging two copies of a problem's .status.json (this device's and the server's) without losing anything."""


def _touched(sess):
    """Roughly when a timer session last changed, in wall-clock seconds."""
    last_event = max((e.get("at", 0) for e in sess.get("events", [])), default=0)
    return max(sess.get("started", 0) + sess.get("paused_total", 0) + last_event, sess.get("paused_at") or 0)


def merge(local, server):
    """History is combined, counts take the higher value, solved wins, the latest attempt's details win, and of
    two running timers the more recently touched one wins (a timer already finished on either side is dropped)."""
    local, server = local or {}, server or {}
    out = {**server, **local}
    out.pop("solved_sig", None)
    out["attempts"] = max(local.get("attempts", 0), server.get("attempts", 0))
    if local.get("solved") or server.get("solved"):
        out["solved"] = True
    langs = set(local.get("solved_langs", [])) | set(server.get("solved_langs", []))
    if langs:
        out["solved_langs"] = sorted(langs)
    newer = local if local.get("last_at", "") >= server.get("last_at", "") else server
    for key in ("last", "last_lang", "last_at"):
        if key in newer:
            out[key] = newer[key]
    history = {round(h.get("started", 0), 3): h for h in server.get("history", []) + local.get("history", [])}
    if history:
        out["history"] = [history[k] for k in sorted(history)]
    sessions = [s for s in (local.get("session"), server.get("session")) if s and round(s.get("started", 0), 3) not in history]
    out.pop("session", None)
    if sessions:
        out["session"] = max(sessions, key=_touched)
    return out
