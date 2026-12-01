"""Base class for tests against the real Worker: one local Worker, fake GitHub and examples sandbox per class."""
import sys
import unittest
from unittest import mock

from tests.fake_github import FakeGitHub
from tests.support import Sandbox
from tests.worker import LocalWorker, available

# Stands in for the user's browser: follows GitHub's redirect back to the loopback URL, without blocking judge.
BROWSER = "import os, sys, urllib.request\nif os.fork() == 0:\n    urllib.request.urlopen(sys.argv[1]).read()\n"


@unittest.skipUnless(available(), "server/node_modules not installed (npm install --prefix server)")
class WorkerCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.box = Sandbox().__enter__()
        cls.github = FakeGitHub()
        cls.worker = LocalWorker(cls.box.tmp, cls.github)
        (cls.box.tmp / "browser.py").write_text(BROWSER)
        cls.box.env.update({"JUDGE_SERVER": cls.worker.url, "BROWSER": f"{sys.executable} {cls.box.tmp / 'browser.py'} %s"})
        cls.keys = mock.patch.dict("os.environ", {k: cls.box.env[k] for k in ("JUDGE_KEYSTORE", "JUDGE_KEY_FILE")})
        cls.keys.start()

    @classmethod
    def tearDownClass(cls):
        cls.keys.stop()
        cls.worker.stop()
        cls.github.stop()
        cls.box.__exit__(None, None, None)

    def sign_in(self, login):
        self.github.login = login
        r = self.box.judge("login", "--device", timeout=60)
        self.assertEqual(r.returncode, 0, r.out)
