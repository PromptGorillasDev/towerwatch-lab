import io
import unittest
from contextlib import redirect_stdout

from towerwatch.cli import main


def run(*argv):
    out = io.StringIO()
    with redirect_stdout(out):
        code = main(list(argv))
    return code, out.getvalue()


class CliTest(unittest.TestCase):
    def test_status_counts_towers(self):
        code, out = run("status")
        self.assertEqual(code, 0)
        self.assertIn("Towers:  40", out)

    def test_alerts_runs(self):
        code, out = run("alerts")
        self.assertEqual(code, 0)
        self.assertIn("camera_offline", out)


if __name__ == "__main__":
    unittest.main()
