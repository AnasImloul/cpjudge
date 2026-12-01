"""The generated stdin harness in every language: each solution must print exactly the expected output.
Languages whose toolchain isn't installed are skipped."""
import tempfile
import unittest
from pathlib import Path

from tests.cases_basic import CASES as BASIC
from tests.cases_formats import CASES as FORMATS
from tests.support import toolchain_ok

from cpjudge.infra.langs.registry import load_langs
from cpjudge.judging.signature.program import function_mode, solution_program

EXT = {"python": "py", "cpp": "cpp", "c": "c", "java": "java", "go": "go", "rust": "rs", "js": "js", "ts": "ts",
       "ruby": "rb"}


class HarnessTest(unittest.TestCase):
    def check(self, cases):
        langs = load_langs()
        for name, case in cases.items():
            with tempfile.TemporaryDirectory() as d:
                pdir = Path(d)
                (pdir / "problem.toml").write_text('title = "harness"\n')
                (pdir / "io.toml").write_text(case["io"])
                for lang, code in case["code"].items():
                    with self.subTest(case=name, lang=lang):
                        if not toolchain_ok(langs[lang]):
                            self.skipTest(f"{lang} toolchain not installed")
                        src = pdir / f"solution.{EXT[lang]}"
                        src.write_text(code)
                        self.assertIsNotNone(function_mode(pdir, src, langs), "not detected as a function solution")
                        prog = solution_program(pdir, src, langs)
                        ok, msg = prog.build()
                        self.assertTrue(ok, msg)
                        r = prog.run(case["input"].encode(), 60)
                        self.assertEqual(r.code, 0, r.err.decode())
                        self.assertEqual(r.out.decode(), case["expected"])

    def test_basic_formats(self):
        self.check(BASIC)

    def test_inline_count_mixed_and_variable_arity(self):
        self.check(FORMATS)


if __name__ == "__main__":
    unittest.main()
