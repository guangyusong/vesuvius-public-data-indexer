import importlib.util
import pathlib
import unittest


SCRIPT_PATH = pathlib.Path(__file__).resolve().parents[1] / "scripts" / "smoke_read_zarr_chunk.py"
SPEC = importlib.util.spec_from_file_location("smoke_read_zarr_chunk", SCRIPT_PATH)
smoke = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(smoke)


class SmokeReadZarrChunkTests(unittest.TestCase):
    def test_chunk_url(self):
        self.assertEqual(
            smoke.chunk_url("https://example.test/a.zarr/", "5", [2, 0, 0]),
            "https://example.test/a.zarr/5/2/0/0",
        )

    def test_byte_stats(self):
        stats = smoke.byte_stats(bytes([0, 2, 4]))
        self.assertEqual(stats["byte_count"], 3)
        self.assertEqual(stats["min"], 0)
        self.assertEqual(stats["max"], 4)
        self.assertEqual(stats["mean"], 2.0)
        self.assertEqual(
            stats["sha256"],
            "95a52fbc37d8806e535830ee084bc1a566a53686be5c3b63a371f18db9fe7062",
        )

    def test_selects_coarsest_array_by_default(self):
        volume = {"name": "v.zarr", "zarr": {"arrays": [{"path": "0"}, {"path": "1"}]}}
        self.assertEqual(smoke.select_array(volume, None), {"path": "1"})


if __name__ == "__main__":
    unittest.main()
