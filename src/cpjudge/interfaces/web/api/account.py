"""Sign in to the judge server from the browser. The page asks for a GitHub URL, GitHub redirects back to
/auth/callback on this local server, and the callback finishes the sign-in and returns to the page."""
from urllib.parse import urlencode

from ....accounts.login import BrowserLogin, logout, resolve_server
from ....core.errors import JudgeError
from ....infra.remote.session import load_session

MAX_PENDING = 5


def status(ctx, params):
    """From the saved session only: no network call on page load."""
    s = load_session()
    return {"signed_in": bool(s), "login": s and s.get("login"), "server": resolve_server()}


def login(ctx, params):
    flow = BrowserLogin(resolve_server(), f"http://127.0.0.1:{ctx.port}/auth/callback", "judge web")
    while len(ctx.signins) >= MAX_PENDING:
        ctx.signins.pop(next(iter(ctx.signins)))
    ctx.signins[flow.state] = (flow, params.get("problem") or "")
    return {"url": flow.authorize_url}


def logout_(ctx, params):
    logout()
    return status(ctx, params)


def callback(ctx, query):
    """Finish a sign-in started by login(); returns where to send the browser (the page, with the outcome)."""
    flow, slug = ctx.signins.pop(query.get("state") or "", (None, ""))
    fragment = {"t": ctx.token}
    if flow is None:
        fragment["signin_error"] = "this sign-in link expired or was already used; try again"
    else:
        try:
            fragment["signin"] = flow.finish(query)["login"]
        except JudgeError as e:
            fragment["signin_error"] = str(e)
    page = f"/?{urlencode({'p': slug})}" if slug else "/"
    return f"{page}#{urlencode(fragment)}"
