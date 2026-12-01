"""Syncing the open problem with the judge server from the browser (when the workspace has `sync = true`)."""
from ....sync.workspace import auto_sync, resolve, sync_enabled


def outcome(pdir):
    """Sync now and describe it for the page: {enabled, error, pulled, conflicts}."""
    result, error = auto_sync(pdir)
    return {"enabled": sync_enabled(pdir), "error": error, "pulled": result.pulled if result else [],
            "conflicts": result.conflicts if result else []}


def sync_now(ctx, params):
    with ctx.lock:
        return outcome(ctx.problem(params).pdir)


def settle(ctx, params):
    pdir = ctx.problem(params).pdir
    with ctx.lock:
        resolve(pdir, params["file"], params["choice"])
        return outcome(pdir)
