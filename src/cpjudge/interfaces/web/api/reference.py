from pathlib import Path

from ....infra.langs.registry import lang_for, load_langs
from ....judging.reveal.reference import reference
from ....judging.reveal.unlock import is_unlocked


def load(ctx, params):
    """The reference solution once the problem is solved, else just {unlocked: false}."""
    pdir = ctx.problem(params).pdir
    if not is_unlocked(pdir):
        return {"unlocked": False}
    name, code = reference(pdir)
    lang, _ = lang_for(Path(name), load_langs())
    return {"unlocked": True, "file": name, "lang": lang, "code": code}
