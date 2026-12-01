import argparse
import sys

from ...core.errors import CompileError, JudgeError
from ...infra.storage.sealed import judge_session
from .commands import MODULES
from .term import red, truncate, verdict_str


def build_parser():
    ap = argparse.ArgumentParser(prog="judge", description="Local competitive programming judge.")
    sub = ap.add_subparsers(dest="cmd", metavar="<command>")
    for module in MODULES:
        module.register(sub)
    p = sub.add_parser("help", help="show this help")
    p.set_defaults(fn=lambda a: ap.print_help())
    return ap


def dispatch(args):
    """Run a command and map failures to messages and exit codes."""
    try:
        with judge_session():
            return args.fn(args) or 0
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
