"""io.toml parsing: valid specs become function parameters, and mistakes are reported clearly."""
import tomllib
import unittest

import tests.support  # noqa: F401  (puts src/ on sys.path)
from cpjudge.core.errors import JudgeError
from cpjudge.judging.signature import emit
from cpjudge.judging.signature.langs import TABLES
from cpjudge.judging.signature.spec import parse_spec

KINGS = """
function = "min_kings"
[[input]]
names = ["n", "q"]
type = "int"
param = false
[[input]]
name = "grid"
type = "str[]"
lines = 3
[[input]]
name = "queries"
type = "int[]"
lines = "q"
[output]
type = "int[]"
"""


def spec(text):
    return parse_spec(tomllib.loads(text))


class SpecTest(unittest.TestCase):
    def test_params_skip_counts(self):
        s = spec(KINGS)
        self.assertEqual(s.params, [("grid", "str[]"), ("queries", "int[]")])
        self.assertFalse(s.cases)

    def test_mixed_and_columns_params(self):
        s = spec('function = "f"\n[[input]]\nnames = ["name", "k"]\ntypes = ["str", "int"]\n'
                 '[[input]]\nnames = ["ops", "vals"]\ntypes = ["str", "int"]\nlines = "k"\n[output]\ntype = "int"\n')
        self.assertEqual(s.params, [("name", "str"), ("k", "int"), ("ops", "str[]"), ("vals", "int[]")])

    def test_python_starter_reads_like_leetcode(self):
        starter = emit.starter(TABLES["python"], spec(KINGS))
        self.assertIn("class Solution:", starter)
        self.assertIn("def minKings(self, grid: list[str], queries: list[int]) -> list[int]:", starter)

    def assertRejected(self, text, fragment):
        with self.assertRaises(JudgeError) as e:
            spec(text)
        self.assertIn(fragment, str(e.exception))

    def test_rejects_bad_function_name(self):
        self.assertRejected('function = "MinKings"\n[output]\ntype = "int"\n', "snake_case")

    def test_rejects_unknown_type(self):
        self.assertRejected('function = "f"\n[[input]]\nname = "x"\ntype = "long"\n[output]\ntype = "int"\n',
                            "unknown type")

    def test_rejects_lines_naming_a_later_value(self):
        self.assertRejected('function = "f"\n[[input]]\nname = "a"\ntype = "int[]"\nlines = "n"\n'
                            '[[input]]\nname = "n"\ntype = "int"\n[output]\ntype = "int"\n', "earlier int")

    def test_rejects_text_with_cases(self):
        self.assertRejected('function = "f"\ncases = true\n[[input]]\nname = "s"\ntype = "text"\n'
                            '[output]\ntype = "int"\n', "cases")

    def test_rejects_types_length_mismatch(self):
        self.assertRejected('function = "f"\n[[input]]\nnames = ["a", "b"]\ntypes = ["int"]\n[output]\ntype = "int"\n',
                            "`types`")

    def test_rejects_counted_scalar(self):
        self.assertRejected('function = "f"\n[[input]]\nname = "a"\ntype = "int"\ncounted = true\n'
                            '[output]\ntype = "int"\n', "`counted`")

    def test_rejects_count_on_scalar_output(self):
        self.assertRejected('function = "f"\n[[input]]\nname = "a"\ntype = "int"\n[output]\ntype = "int"\ncount = true\n',
                            "`count`")


if __name__ == "__main__":
    unittest.main()
