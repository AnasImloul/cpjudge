"""Shared problems against the real Worker: publish a built example, import it into another workspace (inputs
only), get server verdicts, unlock the solution after an Accepted submit, and update to a new version."""
import shutil
from pathlib import Path

from tests.remote_case import WorkerCase

from cpjudge.infra.remote.packs import unpack
from cpjudge.infra.remote.session import signed_in

NEAR = ("import sys\nlines = sys.stdin.read().split('\\n')\nnums, k = list(map(int, lines[1].split())), int(lines[2])\n"
        "seen, pairs = {}, 0\nfor x in nums:\n    pairs += seen.get(k - x, 0)\n    seen[x] = seen.get(x, 0) + 1\n"
        "print(f'{pairs + 1e-9:.10f}')\n")


class PacksTest(WorkerCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.mine = cls.box.tmp / "mine"
        cls.mine.mkdir()
        (cls.mine / "judge.toml").write_text('problems = "."\n')
        cls.ref = (cls.box.problem("pair-sum-count") / ".judge" / "ref.py").read_text()

    def setUp(self):
        self.sign_in("alice")

    def publish(self, slug):
        r = self.box.judge("publish", cwd=self.box.problem(slug))
        self.assertEqual(r.returncode, 0, r.out)
        return r

    def imported(self, slug, *extra):
        r = self.box.judge("import", slug, *extra, cwd=self.mine)
        self.assertEqual(r.returncode, 0, r.out)
        return self.mine / slug

    def test_publish_import_solve(self):
        self.publish("pair-sum-count")
        pdir = self.imported("pair-sum-count")
        self.assertIn("pair-sum-count", self.box.judge("import", "--list", cwd=self.mine).out)
        files = [p.relative_to(pdir).as_posix() for p in pdir.rglob("*") if p.is_file()]
        self.assertTrue(any(f.startswith(".remote/tests/correct/") for f in files), files)
        self.assertFalse([f for f in files if f.endswith(".out") and not f.startswith("samples/")], files)
        self.assertFalse([f for f in files if "ref" in Path(f).stem], files)

        # Right on the small samples (checked locally), wrong on bigger hidden tests (checked by the server).
        (pdir / "solution.py").write_text(self.ref.replace("        return pairs", "        return pairs if len(nums) <= 5 else 0"))
        r = self.box.judge("test", cwd=pdir)
        self.assertEqual(r.returncode, 1, r.out)
        self.assertIn("samples: 3/3 passed", r.out)
        self.assertRegex(r.out, r"WA on m-\S+: line 1: expected '\d+', got '0'")
        self.assertNotEqual(self.box.judge("solution", cwd=pdir).returncode, 0)

        (pdir / "solution.py").write_text(self.ref)
        r = self.box.judge("submit", cwd=pdir)
        self.assertEqual(r.returncode, 0, r.out)
        self.assertIn("Verdict: AC", r.out)
        r = self.box.judge("solution", cwd=pdir)
        self.assertEqual(r.returncode, 0, r.out)
        self.assertIn("def pairSumCount", r.out)

    def test_bundle_has_no_answers(self):
        self.publish("island-count")
        data, _ = signed_in().download("/api/problems/island-count/bundle")
        names = sorted(unpack(data))
        self.assertIn("problem.md", names)
        self.assertIn("validate.py", names)
        self.assertFalse([n for n in names if n.endswith(".out") and not n.startswith("samples/")], names)
        self.assertFalse([n for n in names if n.startswith(("ref.", "brute.", "gen."))], names)

    def test_float_checker_compares_on_the_server(self):
        src = self.box.problem("pair-sum-count")
        float_copy = self.box.problem("pair-float")
        shutil.copytree(src, float_copy, ignore=shutil.ignore_patterns(".build", "solution.*", ".status.json"))
        toml = float_copy / "problem.toml"
        toml.write_text(toml.read_text().replace('checker = "exact"', 'checker = "float:1e-6"'))
        self.publish("pair-float")
        pdir = self.imported("pair-float")
        (pdir / "near.py").write_text(NEAR)
        r = self.box.judge("test", "near.py", cwd=pdir)
        self.assertEqual(r.returncode, 0, r.out)
        (pdir / "near.py").write_text(NEAR.replace("1e-9", "(0.5 if len(nums) > 5 else 0)"))
        r = self.box.judge("test", "near.py", cwd=pdir)
        self.assertEqual(r.returncode, 1, r.out)
        self.assertIn("samples: 3/3 passed", r.out)
        self.assertIn("hidden correctness", r.out)

    def test_new_version_requires_reimport(self):
        self.publish("balanced-brackets")
        pdir = self.imported("balanced-brackets")
        shutil.copy(self.box.problem("balanced-brackets") / ".judge" / "ref.py", pdir / "solution.py")
        self.assertEqual(self.box.judge("test", cwd=pdir).returncode, 0)
        self.publish("balanced-brackets")
        r = self.box.judge("test", cwd=pdir)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("--force", r.out)
        self.imported("balanced-brackets", "--force")
        self.assertTrue((pdir / "solution.py").exists())
        self.assertEqual(self.box.judge("test", cwd=pdir).returncode, 0)

    def test_only_admins_publish_and_only_signed_in_users_import(self):
        self.sign_in("bob")
        r = self.box.judge("publish", cwd=self.box.problem("island-count"))
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("only admins", r.out)
        self.box.judge("logout")
        r = self.box.judge("import", "--list", cwd=self.mine)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("sign in first", r.out)


if __name__ == "__main__":
    import unittest
    unittest.main()
