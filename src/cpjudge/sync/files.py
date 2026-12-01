"""Which files of a problem folder sync, and the per-folder record of what was last synced (.sync.json)."""
import hashlib
import json
import re

SYNCED = re.compile(r"(solution\.[A-Za-z0-9]{1,10}|mytests/[A-Za-z0-9._-]{1,64}\.(in|out))")
STATE = ".sync.json"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def local_files(pdir):
    """{path: sha} of the files that sync."""
    out = {}
    for f in [*pdir.glob("solution.*"), *(pdir / "mytests").glob("*")]:
        rel = f.relative_to(pdir).as_posix()
        if f.is_file() and SYNCED.fullmatch(rel):
            out[rel] = sha(f.read_bytes())
    return out


def load_state(pdir):
    try:
        data = json.loads((pdir / STATE).read_text())
    except (OSError, ValueError):
        data = {}
    return {"files": data.get("files", {}), "rev": data.get("rev", 0), "conflicts": data.get("conflicts", {})}


def save_state(pdir, state):
    (pdir / STATE).write_text(json.dumps(state, indent=2, sort_keys=True) + "\n")
