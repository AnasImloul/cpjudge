import json
import os
import secrets
import urllib.error
import urllib.request

from ...core.errors import JudgeError
from . import tls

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

    def download(self, path):
        """GET raw bytes. Returns (bytes, headers)."""
        return self.request("GET", path, None, {}, raw=True)

    def upload(self, path, fields, files, method="PUT"):
        """multipart/form-data: `fields` {name: str}, `files` {name: (filename, bytes)}."""
        boundary = "cpjudge-" + secrets.token_hex(12)
        parts = [f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n'.encode() + v.encode() + b"\r\n"
                 for k, v in fields.items()]
        parts += [f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"; filename="{name}"\r\n'
                  f"Content-Type: application/octet-stream\r\n\r\n".encode() + data + b"\r\n"
                  for k, (name, data) in files.items()]
        body = b"".join(parts) + f"--{boundary}--\r\n".encode()
        return self.request(method, path, body, {"Content-Type": f"multipart/form-data; boundary={boundary}"})

    def call(self, method, path, body=None):
        data = None if body is None else json.dumps(body).encode()
        return self.request(method, path, data, {"Content-Type": "application/json"} if data is not None else {})

    def request(self, method, path, data, headers, raw=False):
        headers = {"Accept": "application/json", "User-Agent": "cpjudge", **headers}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        req = urllib.request.Request(self.base + path, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=self.timeout, context=tls.context()) as r:
                body = r.read()
                return (body, dict(r.headers)) if raw else json.loads(body or b"{}")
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
