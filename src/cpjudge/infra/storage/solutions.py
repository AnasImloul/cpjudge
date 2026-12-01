import re
from pathlib import Path

from ...core.errors import JudgeError
from ..langs.templates import TEMPLATES


def solution_candidates(pdir):
    """The problem's solution.<ext> files, most recently edited first (not sync conflict copies like
    solution.py.remote)."""
    cands = [f for f in pdir.glob("solution.*") if f.is_file() and re.fullmatch(r"solution\.[A-Za-z0-9]+", f.name)]
    cands.sort(key=lambda f: f.stat().st_mtime, reverse=True)
    return cands


def find_solution(pdir, arg):
    """Returns (path, alternatives): `arg` if given, else the newest solution.* file."""
    if arg:
        p = Path(arg).expanduser()
        if not p.is_absolute():
            p = (Path.cwd() / p).resolve()
        if not p.exists():
            raise JudgeError(f"{arg}: no such file")
        return p, []
    cands = solution_candidates(pdir)
    if not cands:
        raise JudgeError("no solution.* file here. Create one with `judge init <lang>`.")
    return cands[0], cands[1:]


def create_solution(pdir, lang, langs, force=False, template=None):
    dest = pdir / f"solution{langs[lang]['ext'][0]}"
    if dest.exists() and not force:
        raise JudgeError(f"{dest.name} already exists (use --force to overwrite)")
    dest.write_text(template if template is not None else TEMPLATES.get(lang, ""))
    return dest
