import hmac
from urllib.parse import urlencode

from ..core.errors import JudgeError
from ..infra.remote.client import Remote, RemoteError, server_url
from ..infra.remote.pkce import challenge, new_state, new_verifier
from ..infra.remote.session import clear_session, load_session, save_session


def resolve_server(override=None):
    s = load_session()
    return server_url(override, s and s.get("server"))


def _signed_in(server, r):
    save_session(server, r["token"], r["user"]["login"])
    return r["user"]


class BrowserLogin:
    """Redirect flow. Send the browser to `authorize_url`; GitHub redirects it to `redirect_uri` (a loopback URL
    served by the caller) with a code, which finish() exchanges through the server."""

    def __init__(self, server, redirect_uri, label):
        self.server, self.redirect_uri, self.label = server, redirect_uri, label
        cfg = Remote(server).get("/api/auth/config")
        self.state, self.verifier = new_state(), new_verifier()
        self.authorize_url = cfg["authorize_url"] + "?" + urlencode({
            "client_id": cfg["client_id"], "redirect_uri": redirect_uri, "state": self.state,
            "code_challenge": challenge(self.verifier), "code_challenge_method": "S256"})

    def finish(self, params):
        """`params`: the callback's query parameters. Returns the signed-in user."""
        if params.get("error"):
            raise JudgeError(f"GitHub sign-in failed: {params.get('error_description') or params['error']}")
        if not hmac.compare_digest(params.get("state") or "", self.state):
            raise JudgeError("the sign-in response didn't match this request; start again")
        if not params.get("code"):
            raise JudgeError("GitHub didn't send an authorization code")
        r = Remote(self.server).post("/api/auth/github", {
            "code": params["code"], "code_verifier": self.verifier, "redirect_uri": self.redirect_uri,
            "label": self.label})
        return _signed_in(self.server, r)


class DeviceLogin:
    """Device flow, for machines without a browser: show `user_code` and `verification_uri`, then poll()."""

    def __init__(self, server, label):
        self.server, self.label = server, label
        r = Remote(server).post("/api/auth/device/start")
        self.device_code, self.user_code = r["device_code"], r["user_code"]
        self.verification_uri = r["verification_uri"]
        self.interval, self.expires_in = int(r.get("interval") or 5), int(r.get("expires_in") or 900)

    def poll(self):
        """One check: the signed-in user, or None while the user hasn't approved yet."""
        r = Remote(self.server).post("/api/auth/device/poll", {"device_code": self.device_code, "label": self.label})
        if r.get("status") == "pending":
            self.interval += 5 if r.get("slow_down") else 0
            return None
        return _signed_in(self.server, r)


def whoami():
    """(server, user) for the saved session, checked against the server."""
    s = load_session()
    if not s:
        raise JudgeError("not signed in; run `judge login`")
    return s["server"], Remote(s["server"], s["token"]).get("/api/me")["user"]


def logout():
    """Ends the session on the server (best effort) and forgets it locally. Returns the old session or None."""
    s = load_session()
    if not s:
        return None
    try:
        Remote(s["server"], s["token"]).post("/api/auth/logout")
    except (RemoteError, JudgeError):
        pass
    finally:
        clear_session()
    return s


def delete_account():
    """Deletes your account and everything the server holds for it, then forgets the session. Returns the login."""
    s = load_session()
    if not s:
        raise JudgeError("not signed in; run `judge login`")
    r = Remote(s["server"], s["token"]).call("DELETE", "/api/me")
    clear_session()
    return r["deleted"]
