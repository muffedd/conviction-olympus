"""Deploy and CLI entry points stay wired."""

from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

import offline  # noqa: F401

ROOT = Path(__file__).resolve().parents[1]


class Entrypoints(unittest.TestCase):
    def test_vercel_api_re_exports_the_wsgi_app(self):
        import api.index
        import wsgi

        self.assertIs(api.index.app, wsgi.app)

    def test_python_m_conviction_help_exits_zero(self):
        proc = subprocess.run(
            [sys.executable, "-m", "conviction", "--help"],
            capture_output=True,
            text=True,
            timeout=30,
            cwd=str(ROOT),
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("run", proc.stdout.lower())


if __name__ == "__main__":
    unittest.main()