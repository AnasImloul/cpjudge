from pathlib import Path

from .....infra.langs.registry import load_langs
from .....infra.storage.meta import read_meta
from .....infra.storage.paths import find_problem
from .....judging.cases.select import case_groups, match_cases
from .....judging.checkers.registry import get_checker
from .....judging.engine.suite import run_suite
from .....judging.signature.program import solution_program
from .....judging.timer.attempts import record_attempt
from ...printer.selection import list_cases, run_cases
from ...printer.suite import print_header, print_suite
from ...term import truncate, verdict_str
from .common import pick_solution


def cmd_test(args, submit=False):
    pdir = find_problem(args.file and Path(args.file).expanduser().resolve())
    meta = read_meta(pdir)
    langs = load_langs()
    if getattr(args, "list", False):
        list_cases(case_groups(pdir, meta, langs))
        return 0
    cases = getattr(args, "case", None)
    sol = pick_solution(pdir, args.file)
    prog = solution_program(pdir, sol, langs)
    built, msg = prog.build()
    if not built:
        if not cases:
            record_attempt(pdir, "submit" if submit else "test", "CE", "compile", prog.lang, sol)
        print(verdict_str("CE") + f" compiling {sol.name}:\n" + truncate(msg, 4000))
        return 1
    checker = get_checker(pdir, meta, langs)
    if cases:
        limit = float(meta.get("time_limit", 2.0))
        return run_cases(prog, checker, match_cases(case_groups(pdir, meta, langs), cases), limit)
    events = run_suite(pdir, meta, langs, prog, checker, sol, submit)
    print_header(pdir, meta, sol, prog)
    return print_suite(events, meta, submit)


def register(sub):
    p = sub.add_parser("test", help="run correctness tests on your solution (-c NAME for one case)")
    p.add_argument("file", nargs="?", help="solution file (default: newest solution.*)")
    p.add_argument("-c", "--case", action="append", metavar="NAME",
                   help="run only this case (repeatable; globs ok; s3 or 3 = sample-3)")
    p.add_argument("-l", "--list", action="store_true", help="list test case names")
    p.set_defaults(fn=lambda a: cmd_test(a, submit=False), syncs=True)

    p = sub.add_parser("submit", help="run correctness + load (speed) tests")
    p.add_argument("file", nargs="?")
    p.set_defaults(fn=lambda a: cmd_test(a, submit=True), syncs=True)
