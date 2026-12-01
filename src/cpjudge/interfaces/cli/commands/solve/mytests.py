import sys
from pathlib import Path

from .....core.errors import InvalidInputError, JudgeError
from .....infra.langs.registry import load_langs
from .....infra.storage.paths import find_problem
from .....judging.cases.mytests import add_mytest
from .....judging.cases.validator import get_validator, run_validator
from ...term import cyan, dim, green, red, truncate


def read_input_arg(args):
    if args.input:
        return Path(args.input).expanduser().read_bytes()
    if sys.stdin.isatty():
        print(dim("paste the test input, then press Ctrl-D on an empty line:"), file=sys.stderr)
    return sys.stdin.buffer.read()


def cmd_add(args):
    pdir = find_problem()
    langs = load_langs()
    data = read_input_arg(args)
    try:
        dest, out = add_mytest(pdir, langs, data, args.name, args.force)
    except InvalidInputError as e:
        print(red("invalid input: ") + str(e))
        print(dim("see the Input and Constraints sections of problem.md"))
        return 1
    print(green(f"added mytests/{dest.name}") + dim(" (valid). It runs on every `judge test`."))
    if out is None:
        print(dim("expected outputs of imported problems stay on the server, so it runs without one"))
    elif not args.quiet:
        print(cyan("--- expected output ---"))
        print(truncate(out.decode(errors="replace").rstrip("\n"), 3000))
    return 0


def cmd_validate(args):
    pdir = find_problem()
    validator = get_validator(pdir, load_langs())
    files = [Path(f) for f in args.files] or sorted((pdir / "mytests").glob("*.in"))
    if not files:
        raise JudgeError("nothing to validate: pass files or add some to mytests/")
    bad = 0
    for f in files:
        ok, msg = run_validator(validator, f.read_bytes())
        bad += not ok
        print(f"  {green('valid') if ok else red('INVALID')}  {f}" + ("" if ok else f": {msg}"))
    return 1 if bad else 0


def register(sub):
    p = sub.add_parser("add", help="add your own test (validated; judge computes the expected output)")
    p.add_argument("name", nargs="?", help="test name (default: t01, t02, ...)")
    p.add_argument("-i", "--input", help="read the input from this file (default: stdin)")
    p.add_argument("-f", "--force", action="store_true")
    p.add_argument("-q", "--quiet", action="store_true", help="don't print the expected output")
    p.set_defaults(fn=cmd_add, syncs=True)

    p = sub.add_parser("validate", help="check input files against the problem's constraints")
    p.add_argument("files", nargs="*", help="default: everything in mytests/")
    p.set_defaults(fn=cmd_validate)
