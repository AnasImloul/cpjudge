from ...infra.process.program import compiled
from ...infra.process.runner import describe_exit
from ...infra.storage.paths import find_judge_file
from ...judging.cases.reference import compile_ref, produce_output
from ...judging.cases.validator import get_validator
from ...judging.checkers.registry import get_checker
from ...judging.signature.program import compiled_solution
from ..build.inputs import gen_input, validate_input


def stress(pdir, meta, langs, other_src, n, base, timeout, save_to, user_solution=False):
    """Compare `other_src` against ref on n fresh small inputs (seeds base..base+n-1).

    Yields: start, progress every 50 agreeing tests, then mismatch (input saved to save_to) or done.
    user_solution: `other_src` is the user's file (so it may be function-only, LeetCode style)."""
    ref = compile_ref(pdir, langs)
    other = compiled_solution(pdir, other_src, langs) if user_solution else compiled(other_src, pdir, langs, other_src.name)
    gen = compiled(find_judge_file(pdir, "gen"), pdir, langs, "gen")
    validator = get_validator(pdir, langs)
    checker = get_checker(pdir, meta, langs)
    yield {"type": "start", "name": other_src.name, "n": n, "base": base}
    for i in range(n):
        seed = base + i
        data = gen_input(gen, "small", seed)
        validate_input(validator, data, f"small seed {seed}")
        exp, _ = produce_output(ref, data, f"seed {seed}")
        r = other.run(data, timeout)
        got = r.out.decode(errors="replace")
        if r.timed_out:
            ok, msg = False, f"timeout ({timeout}s)"
        elif r.code != 0:
            ok, msg = False, describe_exit(r.code) + "\n" + r.err.decode(errors="replace")[:1500]
        else:
            ok, msg = checker(data.decode(errors="replace"), exp.decode(errors="replace"), got)
        if not ok:
            save_to.write_bytes(data)
            yield {"type": "mismatch", "seed": seed, "msg": msg, "input": data.decode(errors="replace"),
                   "expected": exp.decode(errors="replace"), "got": got, "saved": save_to}
            return
        if (i + 1) % 50 == 0:
            yield {"type": "progress", "done": i + 1, "n": n}
    yield {"type": "done", "n": n}
