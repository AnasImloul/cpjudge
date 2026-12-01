"""Sealing: answers encrypted with the machine key, every user command still works, nothing decrypted is left
in the problem folder, and the reference solution unlocks only after a real Accepted submit."""
import json
import os
import unittest

from tests.support import Sandbox

from cpjudge.core.errors import JudgeError
from cpjudge.infra.secrets import cipher


class CipherTest(unittest.TestCase):
    def test_round_trip_and_tamper(self):
        key = os.urandom(32)
        blob = cipher.seal(key, b"hidden answers")
        self.assertNotIn(b"hidden answers", blob)
        self.assertEqual(cipher.unseal(key, blob), b"hidden answers")
        tampered = blob[:-20] + bytes([blob[-20] ^ 1]) + blob[-19:]
        for bad_key, data in ((key, tampered), (os.urandom(32), blob)):
            with self.assertRaises(JudgeError):
                cipher.unseal(bad_key, data)


class SealedProblemTest(unittest.TestCase):
    def setUp(self):
        self.box = Sandbox().__enter__()
        self.addCleanup(self.box.__exit__, None, None, None)
        self.pdir = self.box.use_ref_as_solution("pair-sum-count")
        r = self.box.judge("seal", cwd=self.pdir)
        self.assertEqual(r.returncode, 0, r.out)

    def judge(self, *args):
        return self.box.judge(*args, cwd=self.pdir)

    def test_sealed_layout(self):
        self.assertFalse((self.pdir / ".judge").exists())
        self.assertTrue((self.pdir / ".judge.sealed").exists())
        self.assertNotIn(b"pairSumCount", (self.pdir / ".judge.sealed").read_bytes())
        r = self.judge("build")
        self.assertNotEqual(r.returncode, 0, r.out)

    def test_user_commands_work_and_leave_no_plaintext(self):
        for args in (("test",), ("check",), ("stress", "-n", "5")):
            r = self.judge(*args)
            self.assertEqual(r.returncode, 0, r.out)
        built = [p.name for p in (self.pdir / ".build").glob("*")] if (self.pdir / ".build").exists() else []
        self.assertFalse([n for n in built if not n.startswith("solution-")], built)

    def test_other_machine_cannot_open(self):
        self.box.env["JUDGE_KEY_FILE"] = str(self.box.tmp / "other-key")
        (self.box.tmp / "other-key").write_text(os.urandom(32).hex())
        r = self.judge("test")
        self.assertNotEqual(r.returncode, 0, r.out)
        self.assertIn("another machine", r.out)

    def test_solution_unlocks_only_after_accepted_submit(self):
        r = self.judge("solution")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("unlocks after", r.out)
        status = self.pdir / ".status.json"
        status.write_text(json.dumps({"solved": True, "solved_sig": "0" * 32}))
        self.assertNotEqual(self.judge("solution").returncode, 0, "a forged signature unlocked it")
        r = self.judge("submit")
        self.assertEqual(r.returncode, 0, r.out)
        r = self.judge("solution")
        self.assertEqual(r.returncode, 0, r.out)
        self.assertIn("def pairSumCount", r.out)


if __name__ == "__main__":
    unittest.main()
