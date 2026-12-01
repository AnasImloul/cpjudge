"""Signing in with GitHub against the real Worker (run locally by wrangler dev) and a fake GitHub: the CLI's
browser and device flows, the allowlist, PKCE and state checks, sign-out, and sign-in from the web UI.
Skipped unless the server's npm dependencies are installed (cd server && npm install)."""
import base64
import hashlib
import json
import subprocess
import sys
import urllib.error
import urllib.request

from tests.remote_case import WorkerCase

from cpjudge.accounts.login import BrowserLogin
from cpjudge.core.errors import JudgeError
from cpjudge.infra.remote.client import Remote, RemoteError
from cpjudge.infra.remote.session import load_session


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


class AccountTest(WorkerCase):
    def setUp(self):
        self.github.login = "alice"
        self.box.judge("logout")

    def test_browser_login_whoami_logout(self):
        r = self.box.judge("login", timeout=60)
        self.assertEqual(r.returncode, 0, r.out)
        self.assertIn("as alice", r.out)
        self.assertIn("alice (Alice) on", self.box.judge("whoami").out)
        self.assertIn("Signed out", self.box.judge("logout").out)
        r = self.box.judge("whoami")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("not signed in", r.out)

    def test_device_login(self):
        self.github.login = "bob"
        r = self.box.judge("login", "--device", timeout=60)
        self.assertEqual(r.returncode, 0, r.out)
        self.assertIn("WDJB-MJHT", r.out)
        self.assertIn("as bob", r.out)

    def test_allowlist(self):
        self.github.login = "mallory"
        r = self.box.judge("login", timeout=60)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("mallory isn't on this server's allowlist", r.out)
        self.assertIsNone(load_session())

    def test_signed_out_session_is_rejected(self):
        self.assertEqual(self.box.judge("login", timeout=60).returncode, 0)
        token = load_session()["token"]
        self.assertEqual(Remote(self.worker.url, token).get("/api/me")["user"]["login"], "alice")
        self.box.judge("logout")
        with self.assertRaises(RemoteError) as e:
            Remote(self.worker.url, token).get("/api/me")
        self.assertEqual(e.exception.status, 401)

    def authorize(self, flow):
        """What GitHub sends back to the loopback URL for this sign-in, without following it."""
        try:
            urllib.request.build_opener(_NoRedirect).open(flow.authorize_url)
        except urllib.error.HTTPError as e:
            with e:
                query = e.headers["Location"].split("?", 1)[1]
        return dict(p.split("=", 1) for p in query.split("&"))

    def test_state_and_pkce_are_checked(self):
        flow = BrowserLogin(self.worker.url, "http://127.0.0.1:9/auth/callback", "test")
        params = self.authorize(flow)
        with self.assertRaises(JudgeError):
            flow.finish({**params, "state": "forged"})
        flow.verifier = "not-the-verifier-used-for-the-challenge"
        with self.assertRaises(RemoteError) as e:
            flow.finish(params)
        self.assertEqual(e.exception.status, 401)
        self.assertIsNone(load_session())

    def test_only_loopback_redirects(self):
        with self.assertRaises(RemoteError) as e:
            Remote(self.worker.url).post("/api/auth/github", {"code": "x", "code_verifier": "y",
                                                              "redirect_uri": "https://evil.example/auth/callback"})
        self.assertEqual(e.exception.status, 400)

    def test_delete_account(self):
        self.github.login = "bob"
        self.assertEqual(self.box.judge("login", "--device", timeout=60).returncode, 0)
        token = load_session()["token"]
        body = {"path": "solution.py", "base": None, "sha": hashlib.sha256(b"x").hexdigest(), "content": base64.b64encode(b"x").decode()}
        Remote(self.worker.url, token).call("PUT", "/api/sync/some-problem/files", body)
        r = self.box.judge("account", "delete", "--yes")
        self.assertEqual(r.returncode, 0, r.out)
        self.assertIsNone(load_session())
        with self.assertRaises(RemoteError) as e:
            Remote(self.worker.url, token).get("/api/me")
        self.assertEqual(e.exception.status, 401)
        self.assertEqual(self.box.judge("login", "--device", timeout=60).returncode, 0)
        self.assertEqual(Remote(self.worker.url, load_session()["token"]).get("/api/sync")["problems"], {})

    def test_admins_cannot_delete_their_account(self):
        self.assertEqual(self.box.judge("login", "--device", timeout=60).returncode, 0)
        r = self.box.judge("account", "delete", "--yes")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("admins can't delete", r.out)

    def test_zz_sign_in_requests_are_rate_limited(self):
        statuses = set()
        for _ in range(70):
            try:
                Remote(self.worker.url).get("/api/auth/config")
                statuses.add(200)
            except RemoteError as e:
                statuses.add(e.status)
        self.assertEqual(statuses, {200, 429})

    def test_web_sign_in(self):
        web = subprocess.Popen([sys.executable, "-m", "cpjudge", "web", "--no-open", "--port", "18799"],
                               cwd=self.box.ws, env=self.box.env, stdout=subprocess.PIPE, text=True)
        self.addCleanup(lambda: (web.terminate(), web.wait(10), web.stdout.close()))
        url = web.stdout.readline().split()[-1]
        base, token = url.split("/#t=")[0], url.split("#t=")[1]

        def api(method, path):
            req = urllib.request.Request(base + path, method=method, data=b"{}" if method == "POST" else None,
                                         headers={"X-Judge-Token": token, "Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read())

        self.assertFalse(api("GET", "/api/account")["signed_in"])
        with urllib.request.urlopen(api("POST", "/api/account/login")["url"], timeout=60) as r:
            self.assertIn(b"<title>", r.read())
        self.assertEqual(api("GET", "/api/account")["login"], "alice")
        self.assertFalse(api("POST", "/api/account/logout")["signed_in"])


if __name__ == "__main__":
    unittest.main()
