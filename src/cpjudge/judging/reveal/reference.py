from pathlib import PurePosixPath

from ...core.errors import JudgeError
from ...infra.storage.paths import judge_dir
from ...infra.storage.sealed import is_sealed, sealed_files
from .unlock import is_unlocked

LOCKED = "the reference solution unlocks after an Accepted `judge submit`"


def reference(pdir):
    """(file name, source) of the reference solution. Sealed sources are read in memory, never written out."""
    if not is_unlocked(pdir):
        raise JudgeError(LOCKED)
    if is_sealed(pdir):
        files = sealed_files(pdir)
        names = sorted(n for n in files if "/" not in n and PurePosixPath(n).stem == "ref")
        read = lambda n: files[n].decode(errors="replace")  # noqa: E731
    else:
        names = sorted(f.name for f in judge_dir(pdir).glob("ref.*") if f.is_file())
        read = lambda n: (judge_dir(pdir) / n).read_text(errors="replace")  # noqa: E731
    if not names:
        raise JudgeError("this problem has no reference solution")
    return names[0], read(names[0])
