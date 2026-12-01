import json
import os
import urllib.error
import urllib.request

from ...core.errors import JudgeError

DEFAULT_SERVER = "https://judge.imloul.com"


def server_url(override=None, saved=None):
    """--server, else $JUDGE_SERVER, else the server of the saved session, else the default."""
    return (override or os.environ.get("JUDGE_SERVER") or saved or DEFAULT_SERVER).rstrip("/")


class Remote:
    """JSON over HTTPS to a cpjudge server. Errors become JudgeError with the server's message."""

    def __init__(self, base, token=None, timeout=30):
        self.base, self.token, self.timeout = base.rstrip("/"), token, timeout

    def get(self, path):
        return self.call("GET", path)

    def post(self, path, body=None):
        return self.call("POST", path, body or {})

    def call(self, method, path, body=None):
        headers = {"Accept": "application/json", "User-Agent": "cpjudge"}
        data = None
        if body is not None:
            data = json.dumps(body).encode()
            headers["Content-Type"] = "application/json"
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        req = urllib.request.Request(self.base + path, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as r:
                return json.loads(r.read() or b"{}")
        except urllib.error.HTTPError as e:
            with e:
                raise RemoteError(e.code, _message(e.read()) or f"{self.base} answered {e.code}") from None
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            raise JudgeError(f"can't reach {self.base}: {getattr(e, 'reason', e)}") from None


class RemoteError(JudgeError):
    def __init__(self, status, message):
        super().__init__(message)
        self.status = status


def _message(raw):
    try:
        return json.loads(raw).get("error")
    except (ValueError, AttributeError):
        return None
