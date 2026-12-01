import json
from http.server import BaseHTTPRequestHandler
from urllib.parse import parse_qs

from ....core.errors import CompileError, InvalidInputError, JudgeError
from ..api import ROUTES, Stream
from ..api.account import callback
from .responses import send_json, send_redirect, send_static, send_stream


def error_payload(e):
    if isinstance(e, CompileError):
        return 422, {"error": f"{e.label} doesn't compile", "kind": "compile", "output": e.output}
    if isinstance(e, InvalidInputError):
        return 400, {"error": str(e), "kind": "invalid"}
    if isinstance(e, JudgeError):
        return 400, {"error": str(e), "kind": "judge"}
    return 400, {"error": f"bad request: {e!r}", "kind": "request"}


class Handler(BaseHTTPRequestHandler):
    """Routes /api/* to the API (token-guarded) and everything else to static files.
    The server object carries `guard` (Guard) and `ctx` (api.context.Context)."""

    server_version = "judge"

    def log_message(self, *args):
        pass

    def do_GET(self):
        self.route("GET")

    def do_POST(self):
        self.route("POST")

    def route(self, method):
        if not self.server.guard.host_ok(self.headers):
            return send_json(self, 403, {"error": "forbidden host"})
        path, _, query = self.path.partition("?")
        if method == "GET" and path == "/auth/callback":
            return send_redirect(self, callback(self.server.ctx, {k: v[-1] for k, v in parse_qs(query).items()}))
        if not path.startswith("/api/"):
            return send_static(self, path)
        if not self.server.guard.api_ok(self.headers):
            return send_json(self, 403, {"error": "bad or missing token; reopen the page from `judge web`"})
        fn = ROUTES.get((method, path))
        if fn is None:
            return send_json(self, 404, {"error": f"no route {method} {path}"})
        try:
            params = self.read_body() if method == "POST" else {k: v[-1] for k, v in parse_qs(query).items()}
            result = fn(self.server.ctx, params)
        except (JudgeError, KeyError, TypeError, ValueError) as e:
            return send_json(self, *error_payload(e))
        try:
            if isinstance(result, Stream):
                send_stream(self, result.events)
            else:
                send_json(self, 200, result)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def read_body(self):
        n = int(self.headers.get("Content-Length") or 0)
        return json.loads(self.rfile.read(n)) if n else {}
