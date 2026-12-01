from ...core.config import DEFAULT_FACTOR, DEFAULT_FLOOR
from ...core.errors import JudgeError
from ...infra.process.program import compiled
from ...infra.storage.meta import write_meta
from ...infra.storage.paths import find_judge_file, list_tests
from ...judging.cases.reference import compile_ref, produce_output
from ...judging.cases.test import tests_from
from ...judging.checkers.registry import get_checker
from ...judging.engine.verdict import judge_one


def time_limit(worst, meta):
    """Returns (limit, floor, factor): max(time_floor, time_factor * worst), rounded up to 0.1s."""
    factor = float(meta.get("time_factor", DEFAULT_FACTOR))
    floor = float(meta.get("time_floor", DEFAULT_FLOOR))
    return round(max(floor, worst * factor) + 0.049, 1), floor, factor


def calibrate(pdir, meta, langs, ref=None, runs=3):
    """Time ref on the load tests, write time_limit to problem.toml, then check brute TLEs.

    Yields: calibrated, then (if there's a brute) one brute event per load test and brute_summary."""
    ref = ref or compile_ref(pdir, langs)
    load = tests_from(list_tests(pdir, "load"))
    if not load:
        raise JudgeError("no load tests; run `judge build` first")
    worst = 0.0
    for t in load:
        data = t.inp.read_bytes()
        worst = max(worst, min(produce_output(ref, data, t.name)[1] for _ in range(runs)))
    limit, floor, factor = time_limit(worst, meta)
    meta["ref_time"] = round(worst, 3)
    meta["ref_lang"] = ref.lang
    meta["time_limit"] = limit
    write_meta(pdir, meta)
    yield {"type": "calibrated", "worst": worst, "limit": limit, "floor": floor, "factor": factor}
    yield from brute_check(pdir, meta, langs, load, limit)


def brute_check(pdir, meta, langs, load, limit):
    brute_src = find_judge_file(pdir, "brute", required=False)
    if not brute_src:
        return
    brute = compiled(brute_src, pdir, langs, "brute")
    checker = get_checker(pdir, meta, langs)
    tle = 0
    for t in load:
        v, r, _ = judge_one(brute, checker, t, limit)
        tle += v == "TLE"
        yield {"type": "brute", "name": t.name, "verdict": v, "elapsed": r.elapsed, "limit": limit}
    yield {"type": "brute_summary", "tle": tle, "total": len(load)}
