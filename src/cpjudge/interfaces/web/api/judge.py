from ....core.errors import CompileError, JudgeError
from ....infra.langs.registry import load_langs
from ....infra.storage.meta import read_meta
from ....infra.storage.sealed import judge_session
from ....judging.checkers.registry import get_checker
from ....judging.engine.suite import run_suite
from ....judging.signature.program import solution_program
from ....judging.timer.attempts import record_attempt
from .events import serialize
from .stream import Stream


def judge(ctx, params):
    """The Test and Submit buttons: `judge test` / `judge submit`, streamed as events."""
    problem = ctx.problem(params)
    path, _ = problem.solution(params["file"])
    return Stream(guarded(events(ctx, problem.pdir, path, bool(params.get("submit")))))


def events(ctx, pdir, path, submit):
    with ctx.lock, judge_session():
        meta, langs = read_meta(pdir), load_langs()
        prog = solution_program(pdir, path, langs)
        built, msg = prog.build()
        if not built:
            record_attempt(pdir, "submit" if submit else "test", "CE", "compile", prog.lang, path)
            yield {"type": "ce", "output": msg}
            return
        checker = get_checker(pdir, meta, langs)
        suite = run_suite(pdir, meta, langs, prog, checker, path, submit)
        yield {"type": "start", "file": path.name, "lang": prog.lang, "submit": submit}
        for ev in suite:
            yield serialize(ev, meta)


def guarded(evs):
    """Turn failures mid-stream into a final error event (the HTTP status is already sent)."""
    try:
        yield from evs
    except CompileError as e:
        yield {"type": "error", "msg": f"{e.label} doesn't compile", "output": e.output}
    except JudgeError as e:
        yield {"type": "error", "msg": str(e)}
