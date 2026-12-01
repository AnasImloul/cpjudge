from pathlib import Path

from .....core.errors import JudgeError
from .....infra.storage.paths import find_problem
from .....infra.storage.workspace import FILE, find_workspace
from .....sync.engine import sync_problem
from .....sync.workspace import clone, sync_all
from .....infra.remote.session import signed_in
from ... import term


def show(slug, result):
    line = f"{slug:<28} {result.summary()}"
    print(term.yellow(line + f"  conflicts: {', '.join(result.conflicts)}") if result.conflicts else line)


def cmd_sync(args):
    try:
        pdir = None if args.all else find_problem()
    except JudgeError:
        pdir = None
    if pdir:
        show(pdir.name, sync_problem(signed_in(), pdir))
        return 0
    for slug, result in sync_all(find_workspace().problems):
        show(slug, result)
    return 0


def cmd_clone(args):
    root = Path(args.dir or ".").expanduser().resolve()
    root.mkdir(parents=True, exist_ok=True)
    if not (root / FILE).exists():
        (root / FILE).write_text(f'problems = "problems"\nname = "{root.name}"\nsync = true\n')
        (root / "problems").mkdir(exist_ok=True)
    ws = find_workspace(root)
    results, orphans = clone(ws.problems)
    for slug, result in results:
        show(slug, result)
    for slug in orphans:
        print(term.dim(f"{slug:<28} your work is on the server, but the problem isn't (or you can't see it)"))
    print(term.green(f"{len(results)} problems in {ws.problems}") + term.dim(". `judge web` there to start"))
    return 0


def register(sub):
    p = sub.add_parser("sync", help="sync your solutions, tests and progress with the server (here: this problem)")
    p.add_argument("--all", action="store_true", help="every problem in the workspace")
    p.set_defaults(fn=cmd_sync)
    p = sub.add_parser("clone", help="set up a workspace with all your problems and work from the server")
    p.add_argument("dir", nargs="?", help="folder for the workspace (default: here)")
    p.set_defaults(fn=cmd_clone)
