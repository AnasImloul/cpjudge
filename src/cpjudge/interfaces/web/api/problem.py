from ....infra.langs.registry import load_langs
from ....infra.storage.meta import read_meta
from ....infra.storage.solutions import solution_candidates
from ....judging.cases.test import sample_tests
from ....judging.signature.langs import TABLES
from ....judging.signature.spec import load_spec
from .cloud import outcome
from .solution import mtime, payload
from .timer import timer_state


def samples(pdir):
    out = []
    for t in sample_tests(pdir):
        note = t.inp.with_suffix(".md")
        out.append({"name": t.name, "input": t.inp.read_text(),
                    "output": t.exp.read_text() if t.exp.exists() else None,
                    "note": note.read_text().strip() if note.exists() else ""})
    return out


def mytests(pdir):
    d = pdir / "mytests"
    files = sorted(d.glob("*.in")) if d.exists() else []
    return [{"name": f"my-{f.stem}", "stem": f.stem, "input": f.read_text(errors="replace")} for f in files]


def lang_info(name, spec):
    table = TABLES.get(name)
    return {"name": name, "ext": spec["ext"][0], "shorthands": [list(x) for x in getattr(table, "SHORTHANDS", [])],
            "shorthand_note": getattr(table, "SHORTHAND_NOTE", "")}


def io_spec(pdir):
    spec = load_spec(pdir)
    return spec.to_json() if spec else None


def state(ctx, params):
    problem = ctx.problem(params)
    pdir = problem.pdir
    with ctx.lock:
        synced = outcome(pdir)
    meta = read_meta(pdir)
    langs = load_langs()
    sols = solution_candidates(pdir)
    current = None
    if sols:
        path, lang = problem.solution(sols[0].name)
        current = payload(pdir, path, lang)
    return {
        "workspace": ctx.name,
        "slug": pdir.name,
        "title": meta.get("title", pdir.name),
        "difficulty": meta.get("difficulty", ""),
        "time_limit": float(meta.get("time_limit", 2.0)),
        "statement": (pdir / "problem.md").read_text(),
        "samples": samples(pdir),
        "mytests": mytests(pdir),
        "langs": [lang_info(name, spec) for name, spec in langs.items()],
        "solutions": [f.name for f in sols],
        "solution": current,
        "timer": timer_state(pdir),
        "io": io_spec(pdir),
        "sync": synced,
    }


def poll(ctx, params):
    """Cheap status check: the open file's mtime (to spot edits made outside the browser) and the timer."""
    problem = ctx.problem(params)
    path = problem.solution(params["file"])[0] if params.get("file") else None
    return {"mtime": mtime(path) if path else None, "timer": timer_state(problem.pdir)}
