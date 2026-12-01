from .....core.errors import JudgeError
from .....infra.storage.meta import read_meta
from .....infra.storage.paths import find_problem
from .....infra.storage.workspace import Workspace, find_workspace, problem_dirs
from ....web.server import serve
from ...term import bold, dim


def resolve():
    """(workspace, initial problem slug or None) for where `judge web` was started."""
    workspace = find_workspace()
    try:
        pdir = find_problem()
    except JudgeError:
        pdir = None
    if pdir is not None and pdir.parent.resolve() != workspace.problems.resolve():
        workspace = Workspace(pdir.parent.resolve(), pdir.parent.name)
    if pdir is None and not problem_dirs(workspace.problems):
        raise JudgeError(f"no problems in {workspace.problems}. Run `judge web` inside a problem, or in a folder "
                         'whose judge.toml says where the problems are (problems = "path/to/problems").')
    return workspace, pdir.name if pdir is not None else None


def cmd_web(args):
    workspace, initial = resolve()
    if initial:
        label = read_meta(workspace.problems / initial).get("title", initial)
    else:
        label = f"{len(problem_dirs(workspace.problems))} problems in {workspace.name}"

    def ready(url):
        print(bold(f"judge web: {label}") + f"  {url}")
        print(dim("your code is saved to solution.<ext> as you type. Ctrl+C to stop."), flush=True)

    try:
        serve(workspace, initial, args.port, not args.no_open, ready)
    except KeyboardInterrupt:
        print(dim("\nstopped"))
    return 0


def register(sub):
    p = sub.add_parser("web", help="open the browser UI: problem list, statement, editor and tests (localhost only)")
    p.add_argument("--port", type=int, default=8765, help="first port to try (default 8765)")
    p.add_argument("--no-open", action="store_true", help="don't open the browser")
    p.set_defaults(fn=cmd_web)
