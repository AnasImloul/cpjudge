from pathlib import Path

from ....core.errors import JudgeError
from ....infra.langs.registry import lang_for, load_langs
from ....infra.storage.paths import is_remote
from ....judging.reveal.reference import Locked, reference


def load(ctx, params):
    """The reference solution once the problem is solved, else {unlocked: false} with the reason."""
    pdir = ctx.problem(params).pdir
    try:
        name, code = reference(pdir)
    except Locked as e:
        return {"unlocked": False, "reason": str(e) if is_remote(pdir) else None}
    except JudgeError as e:
        if not is_remote(pdir):
            raise
        return {"unlocked": False, "reason": str(e)}
    lang, _ = lang_for(Path(name), load_langs())
    return {"unlocked": True, "file": name, "lang": lang, "code": code}
