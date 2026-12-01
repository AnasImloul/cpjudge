from ...core.errors import JudgeError
from ...infra.remote.client import RemoteError
from ...infra.remote.session import signed_in
from ...infra.storage.meta import read_meta
from ...infra.storage.paths import is_remote, judge_dir
from ...infra.storage.status import load_status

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
    """(file name, source) of the reference solution. Raises Locked until the problem is solved: on the server for
    an imported problem, in .status.json for a local one."""
    if is_remote(pdir):
        return remote_reference(pdir)
    if not load_status(pdir).get("solved"):
        raise Locked(LOCKED)
    refs = sorted(f for f in judge_dir(pdir).glob("ref.*") if f.is_file())
    if not refs:
        raise JudgeError("this problem has no reference solution")
    return refs[0].name, refs[0].read_text(errors="replace")
