from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path
import unittest


class SmokeTests(unittest.TestCase):
    def test_cli_dry_run_and_report_generation(self):
        repo_root = Path(__file__).resolve().parents[1]
        sample = repo_root / "examples" / "testdata" / "random_timeseries_generic.csv"
        self.assertTrue(sample.exists(), f"missing fixture: {sample}")

        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "out"

            # dry-run should succeed and not require output files
            dry = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "plotthickens.cli",
                    "--input",
                    str(sample),
                    "--output",
                    str(out_dir),
                    "--dry-run",
                ],
                cwd=repo_root,
                capture_output=True,
                text=True,
            )
            self.assertEqual(dry.returncode, 0, dry.stderr)

            # normal run should produce reports
            run = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "plotthickens.cli",
                    "--input",
                    str(sample),
                    "--output",
                    str(out_dir),
                ],
                cwd=repo_root,
                capture_output=True,
                text=True,
            )
            self.assertEqual(run.returncode, 0, run.stderr)

            inference = out_dir / "inference.json"
            summary = out_dir / "summary.md"
            self.assertTrue(inference.exists(), "inference.json not generated")
            self.assertTrue(summary.exists(), "summary.md not generated")

            obj = json.loads(inference.read_text(encoding="utf-8"))
            self.assertGreaterEqual(obj.get("files_found", 0), 1)
            selected = obj["results"][0]["time_inference"]["selected"]
            self.assertTrue(selected, "time column was not inferred")


if __name__ == "__main__":
    unittest.main()
