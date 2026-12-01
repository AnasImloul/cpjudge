from ....infra.storage.meta import read_meta
from ....infra.storage.paths import is_built
from ....infra.storage.status import load_status
from ....infra.storage.workspace import problem_dirs


def row(pdir):
    meta, st = read_meta(pdir), load_status(pdir)
    history = st.get("history", [])
    return {
        "slug": pdir.name,
        "title": meta.get("title", pdir.name),
        "difficulty": meta.get("difficulty", ""),
        "solved": bool(st.get("solved")),
        "langs": st.get("solved_langs", []),
        "attempts": st.get("attempts", 0),
        "last": st.get("last"),
        "best": min((h["active"] for h in history), default=None),
        "in_progress": bool(st.get("session")),
        "built": is_built(pdir),
    }


def listing(ctx, params):
    """The problem list: every problem in the workspace with your status on it."""
    return {"workspace": ctx.name, "initial": ctx.initial, "problems": [row(d) for d in problem_dirs(ctx.problems)]}
