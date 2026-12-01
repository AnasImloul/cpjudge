"""The signed-in session: {"server", "token", "login"}, kept in the OS key store like the master key."""
import json

from ...core.errors import JudgeError
from ..secrets.keystore import delete_secret, read_secret, write_secret
from .client import Remote

ACCOUNT = "session"


def load_session():
    raw, _ = read_secret(ACCOUNT)
    try:
        data = json.loads(raw) if raw else None
    except ValueError:
        return None
    return data if isinstance(data, dict) and data.get("token") else None


def save_session(server, token, login):
    return write_secret(ACCOUNT, json.dumps({"server": server, "token": token, "login": login}))


def clear_session():
    delete_secret(ACCOUNT)


def signed_in(server=None, timeout=30):
    """A Remote for the saved session, which must be for `server` when one is given."""
    s = load_session()
    if not s:
        raise JudgeError(f"sign in first: `judge login{f' --server {server}' if server else ''}`")
    if server and s["server"].rstrip("/") != server.rstrip("/"):
        raise JudgeError(f"you're signed in to {s['server']}, not {server}; run `judge login --server {server}`")
    return Remote(s["server"], s["token"], timeout)
