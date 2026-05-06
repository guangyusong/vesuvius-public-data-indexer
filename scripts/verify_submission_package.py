#!/usr/bin/env python3
"""Verify the local Vesuvius data-indexer submission package."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Any


REQUIRED_FILES = [
    ".gitignore",
    "README.md",
    "scripts/build_data_index.py",
    "scripts/smoke_read_zarr_chunk.py",
    "scripts/publish_bundle_to_github.sh",
    "docs/data_indexer.md",
    "docs/data_index_json_fields.md",
    "docs/partial_read_walkthrough.md",
    "examples/data_index_PHerc0332.json",
    "examples/data_index_PHerc0332.md",
    "tests/test_build_data_index.py",
    "tests/test_smoke_read_zarr_chunk.py",
    "reports/2026-05-06_submission_draft_data_indexer.md",
    "reports/2026-05-06_progress_prize_candidate_data_indexer.md",
    "reports/2026-05-06_upstream_placement_note.md",
    "reports/2026-05-06_villa_pr_draft.md",
    "reports/2026-05-06_completion_audit.md",
    "reports/2026-05-06_package_manifest.md",
    "reports/2026-05-06_recovery_and_publish_commands.md",
    "reports/2026-05-06_progress_prize_form_answers.md",
    "reports/data_index_2026-05-06.json",
    "reports/data_index_2026-05-06.md",
    "reports/zarr_chunk_smoke_PHerc0332_2026-05-06.json",
]


FORBIDDEN_SUFFIXES = {
    ".zarr",
    ".ome.zarr",
    ".tif",
    ".tiff",
    ".nrrd",
    ".nii",
    ".gz",
    ".obj",
    ".ply",
    ".stl",
    ".pt",
    ".pth",
    ".ckpt",
    ".safetensors",
    ".onnx",
    ".zip",
    ".7z",
    ".tar",
}


def fail(message: str) -> None:
    raise AssertionError(message)


def load_json(path: Path) -> Any:
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def check_required_files(root: Path) -> list[str]:
    messages: list[str] = []
    for relative in REQUIRED_FILES:
        path = root / relative
        if not path.is_file():
            fail(f"missing required file: {relative}")
    messages.append(f"required files present: {len(REQUIRED_FILES)}")
    return messages


def check_no_raw_data(root: Path) -> list[str]:
    messages: list[str] = []
    offenders: list[str] = []
    for dirname in ("data", "models"):
        base = root / dirname
        if not base.exists():
            continue
        for path in base.rglob("*"):
            if path.is_file() and path.name != ".gitkeep":
                offenders.append(str(path.relative_to(root)))
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        relative = path.relative_to(root)
        if relative.parts and relative.parts[0] in {".git", "dist"}:
            continue
        name = path.name.lower()
        if any(name.endswith(suffix) for suffix in FORBIDDEN_SUFFIXES):
            offenders.append(str(relative))
    if offenders:
        fail("forbidden raw/data/model artifacts found: " + ", ".join(sorted(set(offenders))))
    messages.append("no forbidden raw data/model artifacts found")
    return messages


def check_index_json(root: Path) -> list[str]:
    messages: list[str] = []
    full = load_json(root / "reports/data_index_2026-05-06.json")
    summary = full.get("summary", {})
    expected = {
        "sample_count": 7,
        "zarr_root_count": 24,
        "zarr_archive_count": 4,
        "segment_directory_count": 43,
    }
    for key, value in expected.items():
        if summary.get(key) != value:
            fail(f"unexpected summary {key}: got {summary.get(key)!r}, expected {value!r}")
    warnings = summary.get("warnings", {})
    if warnings.get("filename omits source distance") != 7:
        fail(f"unexpected warning count: {warnings!r}")
    messages.append("full index summary matches expected 2026-05-06 snapshot")

    example = load_json(root / "examples/data_index_PHerc0332.json")
    samples = example.get("samples", [])
    if len(samples) != 1 or samples[0].get("sample_id") != "PHerc0332":
        fail("PHerc0332 example index has unexpected sample list")
    volumes = samples[0].get("categories", {}).get("volumes", {}).get("entries", [])
    if sum(1 for entry in volumes if entry.get("kind") == "zarr") != 4:
        fail("PHerc0332 example does not contain 4 zarr roots")
    messages.append("PHerc0332 example index matches expected sample/volume counts")
    return messages


def check_smoke_report(root: Path) -> list[str]:
    smoke = load_json(root / "reports/zarr_chunk_smoke_PHerc0332_2026-05-06.json")
    stats = smoke.get("stats", {})
    expected_sha = "2937c5757dbd67644f7efac9404a7606d6df75fb4093b9701e23ce15ec704125"
    if stats.get("byte_count") != 2_097_152:
        fail(f"unexpected smoke byte count: {stats.get('byte_count')!r}")
    if stats.get("sha256") != expected_sha:
        fail(f"unexpected smoke sha256: {stats.get('sha256')!r}")
    if "raw chunk bytes" not in smoke.get("policy", ""):
        fail("smoke report policy does not state raw chunk bytes are not written")
    return ["smoke-read report matches expected byte count and hash"]


def run_tests(root: Path) -> list[str]:
    result = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"],
        cwd=root,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )
    if result.returncode != 0:
        print(result.stdout, file=sys.stderr)
        fail("unit tests failed")
    return ["unit tests passed"]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--skip-tests", action="store_true")
    args = parser.parse_args()
    root = args.root.resolve()

    messages: list[str] = []
    messages.extend(check_required_files(root))
    messages.extend(check_no_raw_data(root))
    messages.extend(check_index_json(root))
    messages.extend(check_smoke_report(root))
    if not args.skip_tests:
        messages.extend(run_tests(root))

    for message in messages:
        print(f"OK: {message}")
    print("OK: submission package verification passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
