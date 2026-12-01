from pathlib import PurePosixPath

from ...core.errors import JudgeError
from ...infra.remote.client import RemoteError
from ...infra.remote.session import signed_in
from ...infra.storage.meta import read_meta
from ...infra.storage.paths import is_remote, judge_dir
from ...infra.storage.sealed import is_sealed, sealed_files
from .unlock import is_unlocked

LOCKED = "the reference solution unlocks after an Accepted `judge submit`"


class Locked(JudgeError):
    pass


def remote_reference(pdir):
    """An imported problem's reference, from the server, which hands it out once it has your Accepted submit."""
    try:
        r = signed_in(read_meta(pdir)["remote_server"]).get(f"/api/problems/{pdir.name}/solution")
    except RemoteError as e:
        raise Locked(str(e) if e.status == 403 else f"can't get the solution: {e}") from None
    return r["file"], r["code"]


def reference(pdir):
    """(file name, source) of the reference solution. Sealed sources are read in memory, never written out.
    Raises Locked until the problem is solved."""
    if is_remote(pdir):
        return remote_reference(pdir)
    if not is_unlocked(pdir):
        raise Locked(LOCKED)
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
