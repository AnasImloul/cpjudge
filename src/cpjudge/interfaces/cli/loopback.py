"""A one-shot HTTP server on 127.0.0.1 that receives the OAuth redirect for `judge login`."""
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs

PAGE = ("<!doctype html><meta charset=utf-8><title>judge</title><body style='font:16px system-ui;margin:3em'>"
        "<p>{}</p><p>You can close this tab and go back to the terminal.</p>")


class _Callback(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        path, _, query = self.path.partition("?")
        if path != "/auth/callback" or self.headers.get("Host") != f"127.0.0.1:{self.server.server_port}":
            self.send_error(404)
            return
        self.server.result = {k: v[-1] for k, v in parse_qs(query).items()}
        body = PAGE.format("Signing you in to judge…").encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def receive_redirect(start, timeout=300):
    """Calls start(redirect_uri) once listening, then waits for the redirect. Returns its query parameters,
    or None on timeout."""
    httpd = HTTPServer(("127.0.0.1", 0), _Callback)
    httpd.result, httpd.timeout = None, 1
    try:
        start(f"http://127.0.0.1:{httpd.server_port}/auth/callback")
        deadline = time.monotonic() + timeout
        while httpd.result is None and time.monotonic() < deadline:
            httpd.handle_request()
        return httpd.result
    finally:
        httpd.server_close()
