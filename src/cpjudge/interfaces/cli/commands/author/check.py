from .....core.config import AUTHOR_TIMEOUT
from .....infra.langs.registry import load_langs
from .....judging.signature.program import compiled_solution
from .....infra.storage.meta import read_meta
from .....infra.storage.paths import find_judge_file, find_problem, list_tests
from .....judging.cases.test import sample_tests, tests_from
from .....judging.checkers.registry import get_checker
from ...printer.cases import run_group
from ...term import cyan


def cmd_check(args):
    """Author sanity check: ref must AC its own tests, and so must brute on correctness tests."""
    pdir = find_problem()
    meta = read_meta(pdir)
    langs = load_langs()
    checker = get_checker(pdir, meta, langs)
    limit = float(meta.get("time_limit", 2.0))
    ok_all = True
    for stem in ("ref", "brute"):
        src = find_judge_file(pdir, stem, required=False)
        if not src:
            continue
        prog = compiled_solution(pdir, src, langs)
        print(cyan(f"{stem} on samples + correctness tests"))
        tests = sample_tests(pdir) + tests_from(list_tests(pdir, "correct"))
        ok, _, _ = run_group(prog, checker, tests, AUTHOR_TIMEOUT, stem, True)
        ok_all &= ok
        if stem == "ref":
            print(cyan(f"ref on load tests (limit {limit}s)"))
            ok, _, _ = run_group(prog, checker, tests_from(list_tests(pdir, "load")), limit, "ref load", False)
            ok_all &= ok
    return 0 if ok_all else 1


def register(sub):
    p = sub.add_parser("check", help="[author] verify ref/brute pass the built tests")
    p.set_defaults(fn=cmd_check)
