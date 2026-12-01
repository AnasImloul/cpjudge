import os
import shutil

from .....core.errors import JudgeError
from .....infra.storage.paths import find_problem
from .....infra.storage.workspace import find_workspace
from .....judging.cases.test import sample_tests
from ... import term
from ...mdrender.render import render_markdown


def terminal_width():
    try:
        with open("/dev/tty") as tty:
            cols = os.get_terminal_size(tty.fileno()).columns
    except OSError:
        cols = shutil.get_terminal_size((100, 24)).columns
    return min(cols, 120) - 2


def sample_notes(pdir):
    out = []
    for t in sample_tests(pdir):
        note = t.inp.with_suffix(".md")
        out.append((t.inp.read_text(), t.exp.read_text(),
                    " ".join(note.read_text().split()) if note.exists() else ""))
    return out


def cmd_show(args):
    pdir = find_problem() if not args.slug else find_workspace().problems / args.slug
    f = pdir / "problem.md"
    if not f.exists():
        raise JudgeError(f"{f} not found")
    text = f.read_text()
    if args.raw or not term.USE_COLOR:
        print(text)
        return 0
    width = terminal_width()
    print()
    print(render_markdown(text, width, sample_notes(pdir)))
    print()
    return 0


def register(sub):
    p = sub.add_parser("show", help="print the problem statement")
    p.add_argument("slug", nargs="?")
    p.add_argument("--raw", action="store_true", help="print the markdown source")
    p.set_defaults(fn=cmd_show)
