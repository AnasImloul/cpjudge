import secrets
import webbrowser
from urllib.parse import urlencode
from http.server import ThreadingHTTPServer

from ...core.errors import JudgeError
from .api.context import Context
from .http.guard import Guard
from .http.handler import Handler


def bind(port, tries=20):
    for p in range(port, port + tries):
        try:
            return ThreadingHTTPServer(("127.0.0.1", p), Handler)
        except OSError:
            continue
    raise JudgeError(f"no free port in {port}..{port + tries - 1}")


def serve(workspace, initial=None, port=8765, open_browser=True, on_ready=None):
    """Serve the UI for a workspace on 127.0.0.1 until interrupted, opening `initial` (a problem slug)
    or the problem list. The page gets a fresh per-run token in the URL fragment; API calls without
    it are refused."""
    httpd = bind(port)
    token = secrets.token_urlsafe(18)
    httpd.guard = Guard(httpd.server_port, token)
    httpd.ctx = Context(workspace, initial)
    httpd.ctx.port, httpd.ctx.token = httpd.server_port, token
    page = f"/?{urlencode({'p': initial})}" if initial else "/"
    url = f"http://127.0.0.1:{httpd.server_port}{page}#t={token}"
    if on_ready:
        on_ready(url)
    if open_browser:
        webbrowser.open(url)
    try:
        httpd.serve_forever()
    finally:
        httpd.server_close()
