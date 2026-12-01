"""Syncing whole workspaces: `judge clone` on a new device, `judge sync`, and quiet automatic syncs."""
from ..core.errors import JudgeError
from ..infra.remote.session import load_session, signed_in
from ..infra.storage.paths import is_remote
from ..infra.storage.workspace import find_workspace, problem_dirs
from ..judging.remote.importer import download_bundle, install_bundle
from .engine import CONFLICT, sync_problem
from .files import SYNCED


def sync_enabled(pdir):
    try:
        return find_workspace(pdir).sync and load_session() is not None
    except JudgeError:
        return False


def auto_sync(pdir):
    """Sync one problem if its workspace syncs and you're signed in. Returns (result or None, error message or None):
    being offline never stops a command."""
    if not sync_enabled(pdir):
        return None, None
    try:
        return sync_problem(signed_in(), pdir), None
    except JudgeError as e:
        return None, str(e)


def sync_all(problems_dir):
    remote = signed_in()
    return [(p.name, sync_problem(remote, p)) for p in problem_dirs(problems_dir)]


def clone(problems_dir):
    """Import every problem you can see on the server (refreshing imports with a newer version) and sync your work
    for each. Returns ([(slug, result)], slugs with synced work but no longer on the server)."""
    remote = signed_in(timeout=300)
    listed = remote.get("/api/problems")["problems"]
    synced = remote.get("/api/sync")["problems"]
    out = []
    for p in listed:
        pdir = problems_dir / p["slug"]
        if not pdir.exists() or is_remote(pdir):
            files, version = download_bundle(remote, p["slug"])
            install_bundle(pdir, files, remote.base, version)
        out.append((p["slug"], sync_problem(remote, pdir)))
    return out, sorted(set(synced) - {p["slug"] for p in listed})


def resolve(pdir, path, choice):
    """Settle a conflict: "theirs" puts the server's version (<path>.remote) in place of yours, "mine" keeps yours.
    Either way the .remote copy goes away and the next sync carries on from there."""
    remote_copy = pdir / (path + CONFLICT)
    if not SYNCED.fullmatch(path) or not remote_copy.exists():
        raise JudgeError(f"no conflict waiting for {path}")
    if choice == "theirs":
        remote_copy.replace(pdir / path)
    elif choice == "mine":
        remote_copy.unlink()
    else:
        raise JudgeError('choice must be "mine" or "theirs"')
