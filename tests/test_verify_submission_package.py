import importlib.util
import pathlib
import subprocess
import tempfile
import unittest


SCRIPT_PATH = pathlib.Path(__file__).resolve().parents[1] / "scripts" / "verify_submission_package.py"
SPEC = importlib.util.spec_from_file_location("verify_submission_package", SCRIPT_PATH)
verify = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(verify)


class VerifySubmissionPackageTests(unittest.TestCase):
    def test_publish_helper_is_required_and_documents_contract(self):
        self.assertIn("scripts/publish_bundle_to_github.sh", verify.REQUIRED_FILES)

        helper = pathlib.Path(__file__).resolve().parents[1] / "scripts" / "publish_bundle_to_github.sh"
        result = subprocess.run(
            [str(helper), "--help"],
            check=True,
            capture_output=True,
            text=True,
        )
        self.assertIn("<git-remote-url>", result.stdout)
        self.assertIn("existing GitHub repository", result.stdout)
        self.assertIn("Local git credentials", result.stdout)

    def test_check_no_raw_data_rejects_model_weight(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            root = pathlib.Path(tmpdir)
            (root / "models").mkdir()
            (root / "models" / "model.pt").write_text("not a real model", encoding="utf-8")
            with self.assertRaises(AssertionError):
                verify.check_no_raw_data(root)

    def test_check_smoke_report_accepts_expected_stats(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            root = pathlib.Path(tmpdir)
            report = root / "reports" / "zarr_chunk_smoke_PHerc0332_2026-05-06.json"
            report.parent.mkdir()
            report.write_text(
                """{
                  "policy": "Fetched one Zarr chunk into memory, computed stats, and did not write raw chunk bytes.",
                  "stats": {
                    "byte_count": 2097152,
                    "sha256": "2937c5757dbd67644f7efac9404a7606d6df75fb4093b9701e23ce15ec704125"
                  }
                }""",
                encoding="utf-8",
            )
            self.assertEqual(
                verify.check_smoke_report(root),
                ["smoke-read report matches expected byte count and hash"],
            )


if __name__ == "__main__":
    unittest.main()
