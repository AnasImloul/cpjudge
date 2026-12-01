import sys
from pathlib import Path

from .....infra.langs.registry import load_langs
from .....infra.process.runner import describe_exit
from .....infra.storage.paths import find_problem
from .....judging.signature.program import compiled_solution
from ...term import dim
from .common import pick_solution


def cmd_run(args):
    pdir = find_problem(args.file and Path(args.file).expanduser().resolve())
    langs = load_langs()
    sol = pick_solution(pdir, args.file)
    prog = compiled_solution(pdir, sol, langs)
    data = Path(args.input).read_bytes() if args.input else sys.stdin.buffer.read()
    r = prog.run(data, args.timeout)
    sys.stdout.buffer.write(r.out)
    sys.stdout.flush()
    if r.err:
        sys.stderr.buffer.write(r.err)
    status = "TLE" if r.timed_out else (describe_exit(r.code) if r.code else "ok")
    print(dim(f"[{status}, {r.elapsed * 1000:.0f} ms]"), file=sys.stderr)
    return 0


def register(sub):
    p = sub.add_parser("run", help="run your solution on custom input (stdin or -i file)")
    p.add_argument("file", nargs="?")
    p.add_argument("-i", "--input", help="input file (default: stdin)")
    p.add_argument("-t", "--timeout", type=float, default=10.0)
    p.set_defaults(fn=cmd_run)
