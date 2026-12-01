import shutil

from ...core.errors import JudgeError
from ...infra.secrets import archive, cipher
from ...infra.secrets.keystore import master_key
from ...infra.storage.paths import judge_dir, list_tests
from ...infra.storage.sealed import SEALED


def seal_problem(pdir):
    """Encrypt .judge/ into .judge.sealed with this machine's key, verify it, then delete .judge/."""
    jd = judge_dir(pdir)
    if not jd.is_dir():
        raise JudgeError("already sealed" if (pdir / SEALED).exists() else "nothing to seal: no .judge/ folder")
    if not list_tests(pdir, "correct"):
        raise JudgeError("build the tests first (`judge build`), then seal")
    data = archive.pack(jd)
    key, store = master_key(create=True)
    blob = cipher.seal(key, data)
    files = archive.unpack(data)
    if archive.unpack(cipher.unseal(key, blob)) != files:
        raise JudgeError("the sealed copy didn't read back correctly; nothing was changed")
    tmp = pdir / f"{SEALED}.tmp"
    tmp.write_bytes(blob)
    tmp.replace(pdir / SEALED)
    shutil.rmtree(jd)
    shutil.rmtree(pdir / ".build" / "check", ignore_errors=True)
    return {"files": len(files), "bytes": len(blob), "store": store}
