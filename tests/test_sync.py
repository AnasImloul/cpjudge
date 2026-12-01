"""Your work on two devices (two workspaces with their own key stores, signed in as the same user): solutions,
mytests and progress follow you, conflicts keep both versions, and being offline never blocks a command."""
import json
import subprocess
import sys
import urllib.error
import urllib.request

from tests.remote_case import WorkerCase

SLUG = "pair-sum-count"


class SyncTest(WorkerCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.ref = (cls.box.problem(SLUG) / ".judge" / "ref.py").read_text()
        cls.env_b = {**cls.box.env, "JUDGE_KEY_FILE": str(cls.box.tmp / "device-b-key")}
        cls.github.login = "alice"
        for env in (cls.box.env, cls.env_b):
            assert cls.box.judge("login", "--device", env=env, timeout=60).returncode == 0
        assert cls.box.judge("publish", cwd=cls.box.problem(SLUG)).returncode == 0
        cls.a = cls.box.tmp / "device-a"
        assert cls.box.judge("clone", str(cls.a)).returncode == 0
        cls.pa = cls.a / "problems" / SLUG

    def device_b(self, name):
        root = self.box.tmp / name
        r = self.box.judge("clone", str(root), env=self.env_b)
        self.assertEqual(r.returncode, 0, r.out)
        return root / "problems" / SLUG

    def b(self, *args, cwd):
        return self.box.judge(*args, cwd=cwd, env=self.env_b)

    def test_work_follows_you(self):
        (self.pa / "solution.py").write_text(self.ref)
        (self.pa / "t.txt").write_text("2\n1 1\n2\n")
        self.assertEqual(self.box.judge("add", "tiny", "-i", "t.txt", cwd=self.pa).returncode, 0)
        pb = self.device_b("b1")
        self.assertEqual((pb / "solution.py").read_text(), self.ref)
        self.assertTrue((pb / "mytests" / "tiny.in").exists())
        (pb / "solution.py").write_text(self.ref + "# edited on b\n")
        (pb / "mytests" / "tiny.in").unlink()
        self.assertEqual(self.b("sync", cwd=pb).returncode, 0)
        r = self.box.judge("test", cwd=self.pa)
        self.assertEqual(r.returncode, 0, r.out)
        self.assertIn("synced from the server", r.out)
        self.assertTrue((self.pa / "solution.py").read_text().endswith("# edited on b\n"))
        self.assertFalse((self.pa / "mytests" / "tiny.in").exists())

    def test_conflict_keeps_both(self):
        (self.pa / "solution.py").write_text(self.ref + "# base\n")
        self.box.judge("sync", cwd=self.pa)
        pb = self.device_b("b2")
        (self.pa / "solution.py").write_text(self.ref + "# from a\n")
        self.box.judge("sync", cwd=self.pa)
        (pb / "solution.py").write_text(self.ref + "# from b\n")
        r = self.b("sync", cwd=pb)
        self.assertIn("conflicts: solution.py", r.out)
        self.assertTrue((pb / "solution.py").read_text().endswith("# from b\n"))
        self.assertTrue((pb / "solution.py.remote").read_text().endswith("# from a\n"))
        (pb / "solution.py.remote").unlink()
        self.b("sync", cwd=pb)
        self.box.judge("sync", cwd=self.pa)
        self.assertTrue((self.pa / "solution.py").read_text().endswith("# from b\n"))

    def test_progress_merges(self):
        (self.pa / "solution.py").write_text(self.ref)
        self.box.judge("start", cwd=self.pa)
        self.assertEqual(self.box.judge("submit", cwd=self.pa).returncode, 0)
        pb = self.device_b("b3")
        status = json.loads((pb / ".status.json").read_text())
        self.assertTrue(status["solved"])
        self.assertEqual(len(status["history"]), 1)
        self.b("start", cwd=pb)
        self.box.judge("sync", cwd=self.pa)
        self.assertIn("session", json.loads((self.pa / ".status.json").read_text()))
        self.assertEqual(self.box.judge("solution", cwd=pb, env=self.env_b).returncode, 0)

    def test_offline_never_blocks(self):
        env_c = {**self.box.env, "JUDGE_KEY_FILE": str(self.box.tmp / "device-c-key")}
        (self.box.tmp / "device-c-key.session").write_text(json.dumps({"server": "http://127.0.0.1:9", "token": "cpj_x", "login": "alice"}))
        for cmd in ("start", "stop"):
            r = self.box.judge(cmd, cwd=self.pa, env=env_c)
            self.assertEqual(r.returncode, 0, r.out)
            self.assertIn("sync skipped", r.out)

    def test_web_resolves_a_conflict(self):
        (self.pa / "solution.py").write_text(self.ref + "# base\n")
        self.box.judge("sync", cwd=self.pa)
        pb = self.device_b("b4")
        (self.pa / "solution.py").write_text(self.ref + "# theirs\n")
        self.box.judge("sync", cwd=self.pa)
        (pb / "solution.py").write_text(self.ref + "# mine\n")
        web = subprocess.Popen([sys.executable, "-m", "cpjudge", "web", "--no-open", "--port", "18798"],
                               cwd=pb.parent.parent, env=self.env_b, stdout=subprocess.PIPE, text=True)
        self.addCleanup(lambda: (web.terminate(), web.wait(10), web.stdout.close()))
        url = web.stdout.readline().split()[-1]
        base, token = url.split("/#t=")[0], url.split("#t=")[1]

        def api(path, body=None):
            req = urllib.request.Request(base + path, data=json.dumps(body).encode() if body is not None else None,
                                         headers={"X-Judge-Token": token, "Content-Type": "application/json"})
            try:
                with urllib.request.urlopen(req, timeout=60) as r:
                    return json.loads(r.read())
            except urllib.error.HTTPError as e:
                with e:
                    self.fail(f"{path}: {e.code} {e.read().decode()}")

        state = api(f"/api/state?p={SLUG}")
        self.assertTrue(state["sync"]["enabled"])
        self.assertEqual(state["sync"]["conflicts"], ["solution.py"])
        api("/api/sync/resolve", {"problem": SLUG, "file": "solution.py", "choice": "theirs"})
        self.assertTrue((pb / "solution.py").read_text().endswith("# theirs\n"))
        self.assertFalse((pb / "solution.py.remote").exists())


if __name__ == "__main__":
    import unittest
    unittest.main()
