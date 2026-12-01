from ....infra.langs.registry import load_langs
from ....infra.storage.meta import read_meta
from ....infra.storage.sealed import judge_session
from ....judging.checkers.registry import get_checker
from ....judging.engine.custom import judge_inputs
from ....judging.signature.program import compiled_solution
from .text import normalize_input, text


def run_inputs(ctx, params):
    """The Run button: judge the solution on the inputs in the Testcase panel."""
    problem = ctx.problem(params)
    path, _ = problem.solution(params["file"])
    inputs = [normalize_input(s) for s in params["inputs"]]
    with ctx.lock, judge_session():
        pdir = problem.pdir
        meta, langs = read_meta(pdir), load_langs()
        prog = compiled_solution(pdir, path, langs)
        checker = get_checker(pdir, meta, langs)
        results = list(judge_inputs(pdir, meta, langs, prog, checker, inputs))
    return {"results": [{"verdict": r["verdict"], "msg": r["msg"], "ms": r["elapsed"] * 1000,
                         "output": text(r["output"]), "stderr": text(r["stderr"]),
                         "expected": text(r["expected"])} for r in results]}
