import json
import mimetypes
from pathlib import Path

STATIC = Path(__file__).resolve().parent.parent / "static"
TYPES = {".js": "text/javascript", ".css": "text/css", ".html": "text/html", ".svg": "image/svg+xml"}


def send_json(handler, status, payload):
    body = json.dumps(payload).encode()
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json")
    handler.send_header("Content-Length", str(len(body)))
    handler.send_header("Cache-Control", "no-store")
    handler.end_headers()
    handler.wfile.write(body)


def send_redirect(handler, location):
    handler.send_response(302)
    handler.send_header("Location", location)
    handler.send_header("Content-Length", "0")
    handler.send_header("Cache-Control", "no-store")
    handler.end_headers()


def send_stream(handler, events):
    """Newline-delimited JSON, one event per line, flushed as produced. The connection closes at the end."""
    handler.send_response(200)
    handler.send_header("Content-Type", "application/x-ndjson")
    handler.send_header("Cache-Control", "no-store")
    handler.end_headers()
    for ev in events:
        handler.wfile.write(json.dumps(ev).encode() + b"\n")
        handler.wfile.flush()


def static_file(path):
    """Resolve a URL path to a file inside static/, or None."""
    rel = "index.html" if path in ("", "/") else path.lstrip("/")
    f = (STATIC / rel).resolve()
    if not f.is_file() or not f.is_relative_to(STATIC):
        return None
    return f


def send_static(handler, path):
    f = static_file(path)
    if f is None:
        return send_json(handler, 404, {"error": "not found"})
    body = f.read_bytes()
    ctype = TYPES.get(f.suffix) or mimetypes.guess_type(f.name)[0] or "application/octet-stream"
    handler.send_response(200)
    handler.send_header("Content-Type", ctype + ("; charset=utf-8" if ctype.startswith("text/") else ""))
    handler.send_header("Content-Length", str(len(body)))
    handler.send_header("Cache-Control", "no-store")
    handler.end_headers()
    handler.wfile.write(body)
