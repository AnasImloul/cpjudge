"""End to end through the CLI on the example problems: correct, wrong and full-program solutions, custom runs,
your own tests, and the author checks."""
import unittest

from tests.support import Sandbox

SLUGS = ["pair-sum-count", "balanced-brackets", "island-count"]
WRONG = {
    "pair-sum-count": "class Solution:\n    def pairSumCount(self, nums, k):\n        return len(nums)\n",
    "balanced-brackets": "class Solution:\n    def isBalanced(self, s):\n        return len(s) % 2 == 0\n",
    "island-count": "class Solution:\n    def islandCount(self, grid):\n        return sum(r.count('#') for r in grid)\n",
}
PROGRAM = """import sys

lines = sys.stdin.read().split("\\n")
nums, k = list(map(int, lines[1].split())), int(lines[2])
seen, pairs = {}, 0
for x in nums:
    pairs += seen.get(k - x, 0)
    seen[x] = seen.get(x, 0) + 1
print(pairs)
"""


class ExamplesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.box = Sandbox().__enter__()

    @classmethod
    def tearDownClass(cls):
        cls.box.__exit__(None, None, None)

    def test_correct_solutions_are_accepted(self):
        for slug in SLUGS:
            with self.subTest(slug=slug):
                pdir = self.box.use_ref_as_solution(slug)
                r = self.box.judge("submit", cwd=pdir)
                self.assertEqual(r.returncode, 0, r.out)
                self.assertIn("Verdict: AC", r.out)
        listing = self.box.judge("list").out
        self.assertEqual(listing.count("solved (python)"), len(SLUGS), listing)

    def test_wrong_solutions_get_wrong_answer(self):
        for slug in SLUGS:
            with self.subTest(slug=slug):
                pdir = self.box.problem(slug)
                (pdir / "wrong.py").write_text(WRONG[slug])
                r = self.box.judge("test", "wrong.py", cwd=pdir)
                self.assertEqual(r.returncode, 1, r.out)
                self.assertIn("WA", r.out)

    def test_full_program_is_accepted(self):
        pdir = self.box.problem("pair-sum-count")
        (pdir / "program.py").write_text(PROGRAM)
        r = self.box.judge("test", "program.py", cwd=pdir)
        self.assertEqual(r.returncode, 0, r.out)
        self.assertIn("hidden correctness", r.out)

    def test_starter_then_run_on_custom_input(self):
        pdir = self.box.problem("island-count")
        (pdir / "solution.py").unlink(missing_ok=True)
        r = self.box.judge("init", "python", cwd=pdir)
        self.assertEqual(r.returncode, 0, r.out)
        self.assertIn("def islandCount(self, grid: list[str]) -> int:", (pdir / "solution.py").read_text())
        (pdir / "solution.py").write_text(WRONG["island-count"])
        (pdir / "in.txt").write_text("2 2\n#.\n.#\n")
        r = self.box.judge("run", "-i", "in.txt", cwd=pdir)
        self.assertEqual(r.returncode, 0, r.out)
        self.assertEqual(r.stdout.splitlines()[0], "2")

    def test_add_validates_and_computes_expected(self):
        pdir = self.box.problem("balanced-brackets")
        (pdir / "case.txt").write_text("2\n{[]}\n[(])\n")
        r = self.box.judge("add", "mixed", "-i", "case.txt", cwd=pdir)
        self.assertEqual(r.returncode, 0, r.out)
        self.assertTrue((pdir / "mytests" / "mixed.in").exists())
        self.assertIn("YES\nNO", r.out)
        (pdir / "bad.txt").write_text("1\n(a)\n")
        r = self.box.judge("add", "bad", "-i", "bad.txt", cwd=pdir)
        self.assertNotEqual(r.returncode, 0, r.out)

    def test_solution_shows_after_a_local_accepted_submit(self):
        with Sandbox() as box:
            pdir = box.use_ref_as_solution("balanced-brackets")
            r = box.judge("solution", cwd=pdir)
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("unlocks after", r.out)
            self.assertEqual(box.judge("submit", cwd=pdir).returncode, 0)
            r = box.judge("solution", cwd=pdir)
            self.assertEqual(r.returncode, 0, r.out)
            self.assertIn("def isBalanced", r.out)

    def test_author_checks_pass(self):
        for slug in SLUGS:
            with self.subTest(slug=slug):
                pdir = self.box.problem(slug)
                r = self.box.judge("check", cwd=pdir)
                self.assertEqual(r.returncode, 0, r.out)
                r = self.box.judge("stress", "-n", "25", cwd=pdir)
                self.assertEqual(r.returncode, 0, r.out)
                self.assertIn("all 25 agree", r.out)


if __name__ == "__main__":
    unittest.main()
