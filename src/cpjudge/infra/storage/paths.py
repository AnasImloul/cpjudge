from pathlib import Path

from ...core.errors import JudgeError
from .sealed import is_sealed, sealed_program, sealed_tests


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


def find_judge_file(pdir, stem, required=True):
    """Path to .judge/<stem>.<ext> (decrypted to a session folder when the problem is sealed)."""
    if is_sealed(pdir):
        names, materialize = sealed_program(pdir, stem)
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
    """The group's .in files: Paths, or in-memory MemFiles for a sealed problem."""
    if is_sealed(pdir):
        return sealed_tests(pdir, group)
    d = judge_dir(pdir) / "tests" / group
    return sorted(d.glob("*.in")) if d.exists() else []


def is_built(pdir):
    return is_sealed(pdir) or bool(list_tests(pdir, "correct"))
