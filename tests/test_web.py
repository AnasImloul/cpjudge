"""The localhost web server: it serves the UI, refuses API calls without the per-run token or from another
host, and answers the main API routes."""
import json
import subprocess
import sys
import unittest
import urllib.error
import urllib.request

from tests.support import Sandbox

PORT = 18765


class WebTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.box = Sandbox().__enter__()
        cls.box.use_ref_as_solution("island-count")
        cls.server = subprocess.Popen([sys.executable, "-m", "cpjudge", "web", "--no-open", "--port", str(PORT)],
                                      cwd=cls.box.ws, env=cls.box.env, stdout=subprocess.PIPE, text=True)
        url = cls.server.stdout.readline().split()[-1]
        cls.base, cls.token = url.split("/#t=")[0].split("/?")[0], url.split("#t=")[1]

    @classmethod
    def tearDownClass(cls):
        cls.server.terminate()
        cls.server.wait(10)
        cls.server.stdout.close()
        cls.box.__exit__(None, None, None)

    def get(self, path, token=True, host=None):
        req = urllib.request.Request(self.base + path)
        if token:
            req.add_header("X-Judge-Token", self.token)
        if host:
            req.add_header("Host", host)
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            with e:
                return e.code, e.read()

    def test_serves_the_page(self):
        status, body = self.get("/", token=False)
        self.assertEqual(status, 200)
        self.assertIn(b"<title>", body)

    def test_api_needs_token_and_right_host(self):
        self.assertEqual(self.get("/api/problems", token=False)[0], 403)
        self.assertEqual(self.get("/api/problems", host="evil.example")[0], 403)

    def test_problem_list_and_state(self):
        status, body = self.get("/api/problems")
        self.assertEqual(status, 200)
        self.assertEqual(sorted(p["slug"] for p in json.loads(body)["problems"]),
                         ["balanced-brackets", "island-count", "pair-sum-count"])
        state = json.loads(self.get("/api/state?p=island-count")[1])
        self.assertEqual(state["io"]["function"], "island_count")
        self.assertEqual(state["solution"]["file"], "solution.py")

    def test_run_judges_custom_input_against_ref(self):
        req = urllib.request.Request(self.base + "/api/run", method="POST", data=json.dumps(
            {"problem": "island-count", "file": "solution.py", "inputs": ["2 2\n#.\n.#\n"]}).encode(),
            headers={"X-Judge-Token": self.token, "Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=120) as r:
            result = json.loads(r.read())["results"][0]
        self.assertEqual((result["verdict"], result["output"].strip(), result["expected"].strip()), ("AC", "2", "2"))


if __name__ == "__main__":
    unittest.main()
