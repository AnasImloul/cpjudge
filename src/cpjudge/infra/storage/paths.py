from pathlib import Path

from ...core.errors import JudgeError
from .meta import read_meta

REMOTE = ".remote"


def find_problem(start=None):
    starts = [Path(start).resolve()] if start else []
    starts.append(Path.cwd().resolve())
    for p in starts:
        if p.is_file():
            p = p.parent
        for d in [p, *p.parents]:
            if (d / "problem.toml").exists():
                return d
    raise JudgeError("not inside a problem folder (no problem.toml found). `cd` into problems/<slug> first.")


def judge_dir(pdir):
    return pdir / ".judge"


def is_remote(pdir):
    """An imported problem: hidden inputs in .remote/, expected outputs and ref on the server."""
    return "remote_server" in read_meta(pdir)


def find_judge_file(pdir, stem, required=True):
    """Path to .judge/<stem>.<ext> (.remote/ for an imported problem)."""
    if is_remote(pdir):
        names = [h.name for h in sorted((pdir / REMOTE).glob(f"{stem}.*")) if h.is_file()]
        materialize = lambda name: pdir / REMOTE / name  # noqa: E731
        if not names and required:
            raise JudgeError(f"this problem was imported: its {stem} stays on the server")
    else:
        names = [h.name for h in sorted(judge_dir(pdir).glob(f"{stem}.*")) if h.is_file()]
        materialize = lambda name: judge_dir(pdir) / name  # noqa: E731
    if not names:
        if required:
            raise JudgeError(f"missing .judge/{stem}.<ext>")
        return None
    if len(names) > 1:
        raise JudgeError(f"multiple .judge/{stem}.* files: {', '.join(names)}")
    return materialize(names[0])


def list_tests(pdir, group):
    """The group's hidden .in files."""
    d = (pdir / REMOTE if is_remote(pdir) else judge_dir(pdir)) / "tests" / group
    return sorted(d.glob("*.in")) if d.exists() else []


def is_built(pdir):
    return bool(list_tests(pdir, "correct"))
