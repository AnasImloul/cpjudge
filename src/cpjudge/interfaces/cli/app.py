import argparse
import sys

from ...core.errors import CompileError, JudgeError
from ...infra.storage.paths import find_problem
from ...sync.workspace import auto_sync
from .commands import MODULES
from .term import dim, red, truncate, verdict_str, yellow


def build_parser():
    ap = argparse.ArgumentParser(prog="judge", description="Local competitive programming judge.")
    sub = ap.add_subparsers(dest="cmd", metavar="<command>")
    for module in MODULES:
        module.register(sub)
    p = sub.add_parser("help", help="show this help")
    p.set_defaults(fn=lambda a: ap.print_help())
    return ap


def sync_target(args):
    """The problem folder to sync around this command, if it changes your work and runs inside a problem."""
    if not getattr(args, "syncs", False):
        return None
    try:
        return find_problem()
    except JudgeError:
        return None


def report_sync(outcome):
    result, error = outcome
    if error:
        print(dim(f"sync skipped: {error}"), file=sys.stderr)
    elif result:
        if result.pulled:
            print(dim(f"synced from the server: {', '.join(result.pulled)}"))
        for path in result.conflicts:
            print(yellow(f"{path} also changed on another device: their version is in {path}.remote. "
                         "Delete it to keep yours, or copy it over yours to take theirs."))


def dispatch(args):
    """Run a command and map failures to messages and exit codes. Commands that change your work sync the
    problem with the server before and after, when the workspace syncs."""
    try:
        pdir = sync_target(args)
        if pdir:
            report_sync(auto_sync(pdir))
        code = args.fn(args) or 0
        if pdir:
            report_sync(auto_sync(pdir))
        return code
    except CompileError as e:
        print(verdict_str("CE") + f" compiling {e.label}:\n" + truncate(e.output, 4000))
        return 1
    except JudgeError as e:
        print(red("error: ") + str(e), file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 130
    except BrokenPipeError:
        return 0


def main():
    ap = build_parser()
    args = ap.parse_args()
    if not getattr(args, "fn", None):
        ap.print_help()
        return
    sys.exit(dispatch(args))
