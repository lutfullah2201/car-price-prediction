import os
import subprocess
import sys
import unittest
from pathlib import Path


class AppConfigTests(unittest.TestCase):
    def test_app_refuses_to_start_without_a_secret_key(self):
        project_root = Path(__file__).resolve().parents[1]
        environment = os.environ.copy()
        environment['SECRET_KEY'] = ''

        result = subprocess.run(
            [sys.executable, '-c', 'import app'],
            cwd=project_root,
            env=environment,
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertNotEqual(result.returncode, 0)
        self.assertIn('SECRET_KEY must be set', result.stderr)


if __name__ == '__main__':
    unittest.main()
