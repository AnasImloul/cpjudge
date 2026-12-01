"""The signed-in session: {"server", "token", "login"}, kept in the OS key store like the master key."""
import json

from ..secrets.keystore import delete_secret, read_secret, write_secret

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
