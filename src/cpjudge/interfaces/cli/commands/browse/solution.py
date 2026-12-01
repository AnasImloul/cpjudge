from .....infra.storage.paths import find_problem
from .....infra.storage.workspace import find_workspace
from .....judging.reveal.reference import reference
from ... import term
from ...syntax import highlight


def cmd_solution(args):
    pdir = find_problem() if not args.slug else find_workspace().problems / args.slug
    name, src = reference(pdir)
    print(term.dim(f"reference solution ({name})"))
    print(highlight(src, name).rstrip("\n"))
    return 0


def register(sub):
    p = sub.add_parser("solution", help="show the reference solution (unlocks after an Accepted submit)")
    p.add_argument("slug", nargs="?")
    p.set_defaults(fn=cmd_solution)
