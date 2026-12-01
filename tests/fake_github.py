"""A stand-in for github.com and api.github.com: the OAuth redirect and device flows (checking the client secret,
redirect URI and PKCE verifier like GitHub does) and GET /user. `login` sets who "signs in"."""
import base64
import hashlib
import json
import secrets
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlencode, urlparse

CLIENT_ID, CLIENT_SECRET = "test-client", "test-secret"


class FakeGitHub(ThreadingHTTPServer):
    def __init__(self):
        super().__init__(("127.0.0.1", 0), _Handler)
        self.login = "alice"
        self.codes, self.devices = {}, {}
        threading.Thread(target=self.serve_forever, daemon=True).start()

    @property
    def url(self):
        return f"http://127.0.0.1:{self.server_port}"

    def stop(self):
        self.shutdown()
        self.server_close()


def _challenge(verifier):
    return base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()


class _Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, body, status=200):
        raw = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        url = urlparse(self.path)
        q = {k: v[-1] for k, v in parse_qs(url.query).items()}
        if url.path == "/login/oauth/authorize":
            assert q["client_id"] == CLIENT_ID and q["code_challenge_method"] == "S256"
            code = secrets.token_hex(8)
            self.server.codes[code] = (self.server.login, q["redirect_uri"], q["code_challenge"])
            self.send_response(302)
            self.send_header("Location", f"{q['redirect_uri']}?{urlencode({'code': code, 'state': q['state']})}")
            self.end_headers()
        elif url.path == "/user":
            login = self.headers.get("Authorization", "").removeprefix("Bearer gho_")
            self.reply({"id": int(hashlib.sha1(login.encode()).hexdigest()[:8], 16), "login": login,
                        "name": login.title(), "avatar_url": None})
        else:
            self.reply({"message": "Not Found"}, 404)

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
        if self.path == "/login/device/code":
            code = secrets.token_hex(8)
            self.server.devices[code] = [self.server.login, 0]
            self.reply({"device_code": code, "user_code": "WDJB-MJHT", "interval": 1, "expires_in": 60,
                        "verification_uri": f"{self.server.url}/login/device"})
        elif self.path == "/login/oauth/access_token" and "device_code" in body:
            entry = self.server.devices.get(body["device_code"])
            if entry is None:
                return self.reply({"error": "expired_token"})
            entry[1] += 1
            self.reply({"error": "authorization_pending"} if entry[1] < 2 else {"access_token": f"gho_{entry[0]}"})
        elif self.path == "/login/oauth/access_token":
            login, redirect, challenge = self.server.codes.pop(body.get("code"), (None, None, None))
            ok = (login and body.get("client_secret") == CLIENT_SECRET and body.get("redirect_uri") == redirect
                  and _challenge(body.get("code_verifier", "")) == challenge)
            self.reply({"access_token": f"gho_{login}"} if ok else {"error": "bad_verification_code"})
        else:
            self.reply({"message": "Not Found"}, 404)
