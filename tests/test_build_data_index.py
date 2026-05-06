import importlib.util
import pathlib
import unittest


SCRIPT_PATH = pathlib.Path(__file__).resolve().parents[1] / "scripts" / "build_data_index.py"
SPEC = importlib.util.spec_from_file_location("build_data_index", SCRIPT_PATH)
build_data_index = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(build_data_index)


class BuildDataIndexTests(unittest.TestCase):
    def test_index_parser_reads_directory_listing_rows(self):
        parser = build_data_index.IndexParser()
        parser.feed(
            """
            <table><tbody>
            <tr><td class="link"><a href="../">Parent directory/</a></td><td>-</td><td>-</td></tr>
            <tr><td class="link"><a href="volumes/">volumes/</a></td><td>-</td><td>2026-May-04 16:29</td></tr>
            <tr><td class="link"><a href="LICENSE.txt">LICENSE.txt</a></td><td>18.9 KiB</td><td>2026-Jan-22 15:03</td></tr>
            </tbody></table>
            """
        )
        self.assertEqual(
            parser.rows,
            [
                {
                    "name": "volumes",
                    "href": "volumes/",
                    "size": "-",
                    "date": "2026-May-04 16:29",
                    "is_dir": "true",
                },
                {
                    "name": "LICENSE.txt",
                    "href": "LICENSE.txt",
                    "size": "18.9 KiB",
                    "date": "2026-Jan-22 15:03",
                    "is_dir": "false",
                },
            ],
        )

    def test_parse_new_volume_name_with_distance(self):
        parsed = build_data_index.parse_volume_name(
            "20251211183505-2.399um-0.2m-78keV-masked.zarr"
        )
        self.assertEqual(parsed["scan_id"], "20251211183505")
        self.assertEqual(parsed["voxel_size_um"], 2.399)
        self.assertEqual(parsed["distance_m"], 0.2)
        self.assertEqual(parsed["energy_kev"], 78.0)
        self.assertTrue(parsed["is_masked"])

    def test_parse_legacy_volume_name_without_distance(self):
        parsed = build_data_index.parse_volume_name("20231027191953-3.240um-53keV-masked.zarr")
        self.assertEqual(parsed["scan_id"], "20231027191953")
        self.assertEqual(parsed["voxel_size_um"], 3.24)
        self.assertIsNone(parsed["distance_m"])
        self.assertEqual(parsed["energy_kev"], 53.0)

    def test_enrich_array_estimates_chunk_grid_count_and_voxels(self):
        enriched = build_data_index.enrich_array(
            {"shape": [257, 128, 1], "chunks": [128, 128, 128], "dtype": "|u1"}
        )
        self.assertEqual(enriched["chunk_grid"], [3, 1, 1])
        self.assertEqual(enriched["chunk_count"], 3)
        self.assertEqual(enriched["voxel_count"], 32896)

    def test_check_zarr_entry_warns_about_missing_distance_only(self):
        entry = {
            "kind": "zarr",
            "scan": build_data_index.parse_volume_name("20231027191953-3.240um-53keV-masked.zarr"),
            "zarr": {
                "zgroup": {"zarr_format": 2},
                "zattrs_keys": ["multiscales"],
                "multiscale_paths": ["0"],
                "arrays": [
                    {
                        "path": "0",
                        "shape": [257, 128, 1],
                        "chunks": [128, 128, 128],
                        "dtype": "|u1",
                        "compressor": None,
                        "chunk_count": 3,
                    }
                ],
            },
        }
        self.assertEqual(build_data_index.check_zarr_entry(entry), ["filename omits source distance"])

    def test_index_summary_counts_artifacts_and_warnings(self):
        index = {
            "samples": [
                {
                    "sample_id": "PHerc0332",
                    "categories": {
                        "volumes": {
                            "entries": [
                                {"kind": "zarr", "warnings": ["filename omits source distance"]},
                                {"kind": "zarr", "warnings": ["filename omits source distance", "missing .zattrs"]},
                                {"kind": "zarr_zip"},
                            ]
                        },
                        "segments": {"entries": [{"kind": "directory"}, {"kind": "file"}]},
                    },
                }
            ]
        }
        self.assertEqual(
            build_data_index.index_summary(index),
            {
                "sample_count": 1,
                "zarr_root_count": 2,
                "zarr_archive_count": 1,
                "segment_directory_count": 1,
                "warnings": {"filename omits source distance": 2, "missing .zattrs": 1},
            },
        )

    def test_compare_indexes_reports_added_and_removed_artifacts(self):
        previous = {
            "generated_at_utc": "old",
            "samples": [
                {
                    "sample_id": "A",
                    "categories": {
                        "volumes": {"entries": [{"name": "old.zarr", "kind": "zarr"}]},
                        "segments": {"entries": [{"name": "old-seg", "kind": "directory"}]},
                    },
                }
            ],
        }
        current = {
            "generated_at_utc": "new",
            "samples": [
                {
                    "sample_id": "B",
                    "categories": {
                        "volumes": {"entries": [{"name": "new.zarr", "kind": "zarr"}]},
                        "segments": {"entries": [{"name": "new-seg", "kind": "directory"}]},
                    },
                }
            ],
        }
        self.assertEqual(
            build_data_index.compare_indexes(previous, current),
            {
                "previous_generated_at_utc": "old",
                "current_generated_at_utc": "new",
                "samples_added": ["B"],
                "samples_removed": ["A"],
                "volumes_added": ["B/volumes/new.zarr"],
                "volumes_removed": ["A/volumes/old.zarr"],
                "segments_added": ["B/segments/new-seg"],
                "segments_removed": ["A/segments/old-seg"],
            },
        )


if __name__ == "__main__":
    unittest.main()
