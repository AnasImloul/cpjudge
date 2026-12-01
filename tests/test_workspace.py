"""Where problems are found: judge.toml first, then the enclosing problem's folder, then CP_HOME, then here."""
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import tests.support  # noqa: F401
from cpjudge.core.errors import JudgeError
from cpjudge.infra.storage import workspace
from cpjudge.infra.storage.workspace import find_workspace


class WorkspaceTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(shutil.rmtree, self.root, True)

    def problem(self, path):
        d = self.root / path
        d.mkdir(parents=True)
        (d / "problem.toml").write_text('title = "x"\n')
        return d

    def test_judge_toml_wins_from_inside_a_problem(self):
        (self.root / "judge.toml").write_text('problems = "set"\nname = "mine"\n')
        samples = self.problem("set/a") / "samples"
        samples.mkdir()
        ws = find_workspace(samples)
        self.assertEqual((ws.problems, ws.name), (self.root / "set", "mine"))

    def test_problem_parent_without_judge_toml(self):
        pdir = self.problem("loose/b")
        self.assertEqual(find_workspace(pdir).problems, self.root / "loose")

    def test_cp_home_then_current_folder(self):
        with mock.patch.object(workspace, "CP_HOME", self.root / "home"):
            self.assertEqual(find_workspace(self.root).problems, self.root / "home" / "problems")
        with mock.patch.object(workspace, "CP_HOME", None):
            self.assertEqual(find_workspace(self.root).problems, self.root)

    def test_missing_problems_folder_is_an_error(self):
        (self.root / "judge.toml").write_text('problems = "nowhere"\n')
        with self.assertRaises(JudgeError):
            find_workspace(self.root)


if __name__ == "__main__":
    unittest.main()
