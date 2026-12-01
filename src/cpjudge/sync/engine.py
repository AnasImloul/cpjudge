"""Sync one problem folder with the server: files by three-way comparison (this device, the last sync, the
server), progress by merging. Nothing is overwritten when both sides changed a file: the server's version is
saved beside yours as <file>.remote until you delete it (keep yours) or copy it over yours (take theirs)."""
import base64
from dataclasses import dataclass, field

from ..infra.remote.client import RemoteError
from ..infra.storage.status import load_status, save_status
from .files import load_state, local_files, save_state
from .progress import merge

CONFLICT = ".remote"


@dataclass
class Result:
    pushed: list = field(default_factory=list)
    pulled: list = field(default_factory=list)
    conflicts: list = field(default_factory=list)
    progress: bool = False

    def summary(self):
        parts = [f"{len(self.pushed)} up" if self.pushed else "", f"{len(self.pulled)} down" if self.pulled else "",
                 "progress" if self.progress else ""]
        return ", ".join(p for p in parts if p) or "up to date"


def sync_problem(remote, pdir):
    server = remote.get(f"/api/sync/{pdir.name}")
    state, res = load_state(pdir), Result()
    _files(remote, pdir, server["files"], state, res)
    _progress(remote, pdir, server["progress"], state, res)
    save_state(pdir, state)
    return res


def _set(base, path, sha):
    if sha is None:
        base.pop(path, None)
    else:
        base[path] = sha


def _blob(remote, pdir, sha):
    return remote.download(f"/api/sync/{pdir.name}/blobs/{sha}")[0]


def _files(remote, pdir, theirs, state, res):
    base, mine_all = state["files"], local_files(pdir)
    for path in sorted(set(mine_all) | set(theirs) | set(base)):
        if path in state["conflicts"]:
            if (pdir / (path + CONFLICT)).exists():
                res.conflicts.append(path)
                continue
            base[path] = state["conflicts"].pop(path)
        mine, srv, was = mine_all.get(path), theirs.get(path), base.get(path)
        if mine == srv:
            _set(base, path, mine)
        elif mine == was or (mine is None and srv != was):
            # Only the server changed, or you deleted a file the server has since changed: take the server's copy.
            _pull(remote, pdir, path, srv)
            _set(base, path, srv)
            res.pulled.append(path)
        elif srv == was or srv is None:
            # Only this device changed (an edit or a deletion), or the server deleted a file you changed.
            _push(remote, pdir, path, srv, mine, state, res)
        else:
            _conflict(remote, pdir, path, srv, state, res)


def _pull(remote, pdir, path, sha):
    dest = pdir / path
    if sha is None:
        dest.unlink(missing_ok=True)
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(_blob(remote, pdir, sha))


def _push(remote, pdir, path, base_sha, mine, state, res):
    body = {"path": path, "base": base_sha, "sha": mine}
    if mine is not None:
        body["content"] = base64.b64encode((pdir / path).read_bytes()).decode()
    try:
        remote.call("PUT", f"/api/sync/{pdir.name}/files", body)
    except RemoteError as e:
        if e.status != 409:
            raise
        srv = remote.get(f"/api/sync/{pdir.name}")["files"].get(path)
        return _conflict(remote, pdir, path, srv, state, res) if srv else None
    _set(state["files"], path, mine)
    res.pushed.append(path)


def _conflict(remote, pdir, path, srv, state, res):
    (pdir / (path + CONFLICT)).write_bytes(_blob(remote, pdir, srv))
    state["conflicts"][path] = srv
    res.conflicts.append(path)


def _progress(remote, pdir, theirs, state, res):
    local, data, rev = load_status(pdir), theirs["data"], theirs["rev"]
    for _ in range(3):
        if not local and not data:
            return
        merged = merge(local, data)
        if merged != local:
            save_status(pdir, merged)
            local, res.progress = merged, True
        if merged == (data or {}):
            state["rev"] = rev
            return
        try:
            state["rev"] = remote.call("PUT", f"/api/sync/{pdir.name}/progress", {"rev": rev, "data": merged})["rev"]
            res.progress = True
            return
        except RemoteError as e:
            if e.status != 409:
                raise
            fresh = remote.get(f"/api/sync/{pdir.name}")["progress"]
            data, rev = fresh["data"], fresh["rev"]
