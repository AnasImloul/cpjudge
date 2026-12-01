import os
import re
import shutil
import subprocess

from .....core.errors import JudgeError
from .....infra.langs.registry import load_langs, resolve_lang
from .....infra.storage.paths import find_problem
from .....infra.storage.solutions import create_solution, solution_candidates
from .....judging.signature.langs import TABLES
from .....judging.signature.program import starter
from ...term import dim, green


def cmd_init(args):
    pdir = find_problem()
    langs = load_langs()
    lang = resolve_lang(args.lang, langs)
    template = None if args.program else starter(pdir, lang)
    dest = create_solution(pdir, lang, langs, force=args.force, template=template)
    kind = "function starter (input is parsed for you)" if template else "full program (read stdin, print stdout)"
    print(f"created {green(dest.name)}: {kind}. Read problem.md, then `judge test` / `judge submit`.")
    shorthands = getattr(TABLES.get(lang), "SHORTHANDS", []) if template else []
    if shorthands:
        print(dim("built in: " + ", ".join(name for name, _ in shorthands)))
    return 0


def tmux(*a):
    r = subprocess.run(["tmux", *a], capture_output=True, text=True)
    if r.returncode != 0:
        raise JudgeError(f"tmux {a[0]} failed: {r.stderr.strip()}")
    return r.stdout.strip()


def open_layout(name, pdir, sol):
    """Statement on the left, editor top-right, shell bottom-right."""
    editor = os.environ.get("EDITOR") or "nvim"
    fmt = "#{pane_id}"
    stmt = tmux("new-session", "-d", "-P", "-F", fmt, "-s", name, "-c", str(pdir),
                "FORCE_COLOR=1 judge show | less -R")
    edit = tmux("split-window", "-h", "-l", "50%", "-P", "-F", fmt, "-t", stmt, "-c", str(pdir),
                f"{editor} {sol.name}")
    tmux("split-window", "-v", "-l", "30%", "-t", edit, "-c", str(pdir))
    tmux("select-pane", "-t", edit)
    tmux("set-option", "-t", name, "mouse", "on")


def cmd_work(args):
    pdir = find_problem()
    if not shutil.which("tmux"):
        raise JudgeError("tmux not found (brew install tmux)")
    existing = sorted(solution_candidates(pdir))
    if existing:
        sol = existing[0]
    else:
        langs = load_langs()
        lang = resolve_lang(args.lang or "python", langs)
        sol = create_solution(pdir, lang, langs, force=True, template=starter(pdir, lang))
        print(f"created {green(sol.name)}")
    name = "cp-" + re.sub(r"[^A-Za-z0-9_-]", "-", pdir.name)
    if subprocess.run(["tmux", "has-session", "-t", name], capture_output=True).returncode != 0:
        open_layout(name, pdir, sol)
    if os.environ.get("TMUX"):
        os.execvp("tmux", ["tmux", "switch-client", "-t", name])
    os.execvp("tmux", ["tmux", "attach-session", "-t", name])


def register(sub):
    p = sub.add_parser("init", help="create solution.<ext> starter for a language")
    p.add_argument("lang")
    p.add_argument("-f", "--force", action="store_true")
    p.add_argument("--program", action="store_true",
                   help="full stdin/stdout program instead of the function starter")
    p.set_defaults(fn=cmd_init, syncs=True)

    p = sub.add_parser("work", help="open a tmux workspace: editor, shell and statement")
    p.add_argument("lang", nargs="?", help="language for a new solution file (default python)")
    p.set_defaults(fn=cmd_work)
