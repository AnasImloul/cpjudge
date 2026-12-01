import random

from .....authoring.stress.compare import stress
from .....infra.langs.registry import load_langs
from .....infra.storage.meta import read_meta
from .....infra.storage.paths import find_judge_file, find_problem, judge_dir
from .....infra.storage.sealed import is_sealed
from .....infra.storage.solutions import find_solution
from ...term import cyan, dim, green, red, truncate


def print_mismatch(ev, other_name, against_file):
    print(f"\n{red('MISMATCH')} on seed {ev['seed']}: {ev['msg']}")
    print(cyan("--- input ---"))
    print(truncate(ev["input"].rstrip("\n"), 2000))
    print(cyan("--- expected ---" if against_file else "--- ref ---"))
    print(truncate(ev["expected"].rstrip("\n"), 2000))
    print(cyan(f"--- {other_name} ---"))
    print(truncate(ev["got"].rstrip("\n"), 2000))
    print(dim(f"saved input to {ev['saved']}"))


def cmd_stress(args):
    pdir = find_problem()
    meta = read_meta(pdir)
    langs = load_langs()
    other_src = find_solution(pdir, args.file)[0] if args.file else find_judge_file(pdir, "brute")
    save_to = pdir / "stress_fail.in" if args.file or is_sealed(pdir) else judge_dir(pdir) / "stress_fail.in"
    base = args.seed if args.seed is not None else random.randrange(10**6, 10**7)
    for ev in stress(pdir, meta, langs, other_src, args.n, base, args.timeout, save_to, user_solution=bool(args.file)):
        kind = ev["type"]
        if kind == "start":
            print(f"stress: {ev['name']} vs ref, {ev['n']} small tests (seeds {ev['base']}..)")
        elif kind == "progress":
            print(dim(f"  {ev['done']}/{ev['n']} ok"))
        elif kind == "mismatch":
            print_mismatch(ev, other_src.name, bool(args.file))
            return 1
        else:
            print(green(f"stress: all {ev['n']} agree"))
    return 0


def register(sub):
    p = sub.add_parser("stress", help="compare brute (or FILE) against ref on random small tests")
    p.add_argument("file", nargs="?", help="compare this file instead of .judge/brute.*")
    p.add_argument("-n", type=int, default=300)
    p.add_argument("--seed", type=int)
    p.add_argument("-t", "--timeout", type=float, default=10.0)
    p.set_defaults(fn=cmd_stress)
