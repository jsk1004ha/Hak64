import subprocess
import sys
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

from Haklang import HyperDimensionalHakbeom


ROOT = Path(__file__).resolve().parents[1]
HAKLANG = ROOT / "Haklang.py"
PUSH64 = ROOT / "examples" / "push64.hak"


def run_cli(args, stdin_text=None):
    return subprocess.run(
        [sys.executable, str(HAKLANG), *args],
        input=stdin_text,
        text=True,
        capture_output=True,
        cwd=ROOT,
        check=False,
    )


class InterpreterCliTests(unittest.TestCase):
    def test_cli_executes_redirected_stdin_instead_of_default_program(self):
        source = PUSH64.read_text(encoding="utf-8")

        result = run_cli(["--fast"], stdin_text=source)

        self.assertEqual(result.returncode, 0)
        self.assertIn("📄 표준 입력 Fast 모드로 실행", result.stdout)
        self.assertIn("\n64 ", result.stdout)
        self.assertNotIn("\n20 ", result.stdout)

    def test_cli_dash_reads_code_from_stdin(self):
        source = PUSH64.read_text(encoding="utf-8")

        result = run_cli(["-", "--fast"], stdin_text=source)

        self.assertEqual(result.returncode, 0)
        self.assertIn("📄 파일 Fast 모드로 실행: 표준 입력", result.stdout)
        self.assertIn("\n64 ", result.stdout)

    def test_run_can_execute_after_previous_exit_on_same_interpreter(self):
        interpreter = HyperDimensionalHakbeom()

        interpreter.run("학범아 밥 먹자~?학범아 그만 먹어!")

        with redirect_stdout(StringIO()):
            interpreter.run("학범아 밥 먹자~쿰?쿰,학범아 그만 먹어!")

        self.assertEqual(interpreter.stack, [1, 128])


if __name__ == "__main__":
    unittest.main()
