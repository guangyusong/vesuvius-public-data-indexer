#!/usr/bin/env python3
"""Build a shallow Vesuvius Challenge public data index.

The public data repository is very large. This script intentionally avoids
recursive bucket walks and only reads browsable HTML directory listings plus
small Zarr metadata files.
"""

from __future__ import annotations

import argparse
import collections
import datetime as dt
import html.parser
import json
import math
import re
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any


DEFAULT_BASE_URL = "https://data.aws.ash2txt.org/samples/"
VOLUME_NAME_RE = re.compile(
    r"^(?P<scan_id>\d{14})-"
    r"(?P<voxel_size_um>\d+(?:\.\d+)?)um-"
    r"(?:(?P<distance_m>\d+(?:\.\d+)?)m-)?"
    r"(?P<energy_kev>\d+(?:\.\d+)?)keV"
    r"(?P<suffix>.*)\.zarr(?:\.zip)?$"
)


class IndexParser(html.parser.HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.in_row = False
        self.in_cell = False
        self.current_href: str | None = None
        self.current_cells: list[str] = []
        self.current_link: str | None = None
        self.rows: list[dict[str, str]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attrs_dict = dict(attrs)
        if tag == "tr":
            self.in_row = True
            self.current_cells = []
            self.current_link = None
        elif self.in_row and tag == "td":
            self.in_cell = True
        elif self.in_cell and tag == "a":
            self.current_href = attrs_dict.get("href")

    def handle_data(self, data: str) -> None:
        if not self.in_cell:
            return
        text = data.strip()
        if not text:
            return
        if self.current_href is not None:
            self.current_link = self.current_href
        if self.current_cells:
            self.current_cells[-1] = f"{self.current_cells[-1]} {text}".strip()
        else:
            self.current_cells.append(text)

    def handle_endtag(self, tag: str) -> None:
        if tag == "a":
            self.current_href = None
        elif tag == "td" and self.in_cell:
            self.in_cell = False
            if not self.current_cells:
                self.current_cells.append("")
            elif len(self.current_cells) < 3:
                self.current_cells.append("")
        elif tag == "tr" and self.in_row:
            self.in_row = False
            if self.current_link and self.current_link != "../":
                cells = self.current_cells + ["", "", ""]
                name = cells[0].removesuffix("/")
                self.rows.append(
                    {
                        "name": name,
                        "href": self.current_link,
                        "size": cells[1],
                        "date": cells[2],
                        "is_dir": str(self.current_link.endswith("/")).lower(),
                    }
                )


def fetch_text(url: str, timeout: float) -> str:
    request = urllib.request.Request(url, headers={"User-Agent": "vesuvius-2026-indexer/0.1"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        charset = response.headers.get_content_charset() or "utf-8"
        return response.read().decode(charset, errors="replace")


def fetch_json(url: str, timeout: float) -> Any | None:
    try:
        return json.loads(fetch_text(url, timeout))
    except (urllib.error.HTTPError, urllib.error.URLError, json.JSONDecodeError, TimeoutError):
        return None


def list_url(url: str, timeout: float) -> list[dict[str, str]]:
    parser = IndexParser()
    parser.feed(fetch_text(url, timeout))
    return parser.rows


def join_url(base: str, href: str) -> str:
    return urllib.parse.urljoin(base, href)


def classify_artifact(name: str, href: str) -> str:
    lower = name.lower()
    if lower.endswith(".zarr"):
        return "zarr"
    if lower.endswith(".zarr.zip"):
        return "zarr_zip"
    if lower.endswith((".zip", ".7z", ".tar", ".tar.gz")):
        return "archive"
    if lower.endswith((".json", ".txt", ".md")):
        return "metadata"
    if lower.endswith((".tif", ".tiff", ".png", ".jpg", ".jpeg")):
        return "image"
    if href.endswith("/"):
        return "directory"
    return "file"


def parse_volume_name(name: str) -> dict[str, Any]:
    match = VOLUME_NAME_RE.match(name)
    if not match:
        return {}
    parsed: dict[str, Any] = match.groupdict()
    for key in ("voxel_size_um", "distance_m", "energy_kev"):
        if parsed[key] is not None:
            parsed[key] = float(parsed[key])
    parsed["is_masked"] = "masked" in parsed.get("suffix", "")
    return parsed


def enrich_array(array: dict[str, Any]) -> dict[str, Any]:
    shape = array.get("shape")
    chunks = array.get("chunks")
    if (
        isinstance(shape, list)
        and isinstance(chunks, list)
        and len(shape) == len(chunks)
        and all(isinstance(value, int) and value > 0 for value in shape + chunks)
    ):
        chunk_grid = [math.ceil(axis / chunk) for axis, chunk in zip(shape, chunks)]
        array["chunk_grid"] = chunk_grid
        array["chunk_count"] = math.prod(chunk_grid)
        array["voxel_count"] = math.prod(shape)
    return array


def summarize_zarr(zarr_url: str, timeout: float) -> dict[str, Any]:
    summary: dict[str, Any] = {"url": zarr_url}
    zattrs = fetch_json(join_url(zarr_url, ".zattrs"), timeout)
    zgroup = fetch_json(join_url(zarr_url, ".zgroup"), timeout)
    if zattrs is not None:
        summary["zattrs_keys"] = sorted(zattrs.keys())
        multiscales = zattrs.get("multiscales")
        if isinstance(multiscales, list):
            summary["multiscale_count"] = len(multiscales)
            datasets = multiscales[0].get("datasets") if multiscales and isinstance(multiscales[0], dict) else None
            if isinstance(datasets, list):
                summary["multiscale_paths"] = [item.get("path") for item in datasets if isinstance(item, dict)]
    if zgroup is not None:
        summary["zgroup"] = zgroup

    try:
        children = list_url(zarr_url, timeout)
    except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError):
        children = []
    array_dirs = [row["href"] for row in children if row["href"].endswith("/")]
    summary["top_level_dirs"] = [href.rstrip("/") for href in array_dirs[:16]]
    arrays: list[dict[str, Any]] = []
    for href in array_dirs[:8]:
        array_url = join_url(zarr_url, href)
        zarray = fetch_json(join_url(array_url, ".zarray"), timeout)
        if not isinstance(zarray, dict):
            continue
        arrays.append(
            enrich_array(
                {
                    "path": href.rstrip("/"),
                    "shape": zarray.get("shape"),
                    "chunks": zarray.get("chunks"),
                    "dtype": zarray.get("dtype"),
                    "compressor": zarray.get("compressor", {}).get("id")
                    if isinstance(zarray.get("compressor"), dict)
                    else zarray.get("compressor"),
                }
            )
        )
    if arrays:
        summary["arrays"] = arrays
    return summary


def summarize_segment(segment_url: str, timeout: float) -> dict[str, Any]:
    summary: dict[str, Any] = {"url": segment_url}
    try:
        entries = list_url(segment_url, timeout)
    except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as exc:
        summary["error"] = repr(exc)
        return summary

    kinds: dict[str, int] = {}
    for entry in entries:
        kind = classify_artifact(entry["name"], entry["href"])
        kinds[kind] = kinds.get(kind, 0) + 1
    summary["entry_count"] = len(entries)
    summary["entry_kinds"] = kinds
    summary["files"] = [
        {
            "name": entry["name"],
            "kind": classify_artifact(entry["name"], entry["href"]),
            "size": entry["size"],
            "date": entry["date"],
        }
        for entry in entries
        if classify_artifact(entry["name"], entry["href"]) != "directory"
    ][:32]

    for metadata_name in ("meta.json", "area_cm2.txt", "author.txt"):
        metadata_url = join_url(segment_url, metadata_name)
        try:
            text = fetch_text(metadata_url, timeout).strip()
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError):
            continue
        if metadata_name.endswith(".json"):
            try:
                summary[metadata_name] = json.loads(text)
            except json.JSONDecodeError:
                summary[metadata_name] = text[:2000]
        else:
            summary[metadata_name] = text[:2000]
    return summary


def check_zarr_entry(entry: dict[str, Any]) -> list[str]:
    warnings: list[str] = []
    if entry.get("kind") != "zarr":
        return warnings
    zarr = entry.get("zarr")
    if not isinstance(zarr, dict):
        return ["missing zarr summary"]
    if "zgroup" not in zarr:
        warnings.append("missing .zgroup")
    if "zattrs_keys" not in zarr:
        warnings.append("missing .zattrs")
    if not zarr.get("arrays"):
        warnings.append("no readable top-level .zarray metadata")
    if "multiscale_paths" not in zarr:
        warnings.append("missing multiscales datasets metadata")
    arrays = zarr.get("arrays", [])
    if isinstance(arrays, list):
        for array in arrays:
            if not isinstance(array, dict):
                continue
            if array.get("dtype") not in {"|u1", "<u1", "uint8"}:
                warnings.append(f"array {array.get('path')} has unexpected dtype {array.get('dtype')}")
            if array.get("compressor") not in {None, "blosc", "gzip", "zlib", "zstd"}:
                warnings.append(f"array {array.get('path')} has uncommon compressor {array.get('compressor')}")
            if not array.get("chunk_count"):
                warnings.append(f"array {array.get('path')} missing chunk-count estimate")
    scan = entry.get("scan", {})
    if not scan:
        warnings.append("could not parse scan metadata from filename")
    elif scan.get("distance_m") is None:
        warnings.append("filename omits source distance")
    return warnings


def index_summary(index: dict[str, Any]) -> dict[str, Any]:
    samples = index.get("samples", [])
    zarr_roots = 0
    zarr_archives = 0
    segment_dirs = 0
    warnings: collections.Counter[str] = collections.Counter()
    for sample in samples:
        categories = sample.get("categories", {})
        volumes = categories.get("volumes", {}).get("entries", [])
        segments = categories.get("segments", {}).get("entries", [])
        for entry in volumes:
            if entry.get("kind") == "zarr":
                zarr_roots += 1
            elif entry.get("kind") == "zarr_zip":
                zarr_archives += 1
            warnings.update(entry.get("warnings", []))
        for entry in segments:
            if entry.get("kind") == "directory":
                segment_dirs += 1
    return {
        "sample_count": len(samples),
        "zarr_root_count": zarr_roots,
        "zarr_archive_count": zarr_archives,
        "segment_directory_count": segment_dirs,
        "warnings": dict(sorted(warnings.items())),
    }


def sample_ids(index: dict[str, Any]) -> set[str]:
    return {sample.get("sample_id", "") for sample in index.get("samples", []) if sample.get("sample_id")}


def artifact_keys(index: dict[str, Any], category_name: str, kinds: set[str] | None = None) -> set[str]:
    keys: set[str] = set()
    for sample in index.get("samples", []):
        sample_id = sample.get("sample_id")
        entries = sample.get("categories", {}).get(category_name, {}).get("entries", [])
        for entry in entries:
            if kinds is not None and entry.get("kind") not in kinds:
                continue
            keys.add(f"{sample_id}/{category_name}/{entry.get('name')}")
    return keys


def compare_indexes(previous: dict[str, Any], current: dict[str, Any]) -> dict[str, Any]:
    previous_samples = sample_ids(previous)
    current_samples = sample_ids(current)
    previous_volumes = artifact_keys(previous, "volumes", {"zarr", "zarr_zip"})
    current_volumes = artifact_keys(current, "volumes", {"zarr", "zarr_zip"})
    previous_segments = artifact_keys(previous, "segments", {"directory"})
    current_segments = artifact_keys(current, "segments", {"directory"})
    return {
        "previous_generated_at_utc": previous.get("generated_at_utc"),
        "current_generated_at_utc": current.get("generated_at_utc"),
        "samples_added": sorted(current_samples - previous_samples),
        "samples_removed": sorted(previous_samples - current_samples),
        "volumes_added": sorted(current_volumes - previous_volumes),
        "volumes_removed": sorted(previous_volumes - current_volumes),
        "segments_added": sorted(current_segments - previous_segments),
        "segments_removed": sorted(previous_segments - current_segments),
    }


def build_index(
    base_url: str,
    timeout: float,
    sample_filter: set[str] | None = None,
    include_segment_details: bool = False,
    check_zarr: bool = False,
) -> dict[str, Any]:
    base_url = base_url.rstrip("/") + "/"
    generated_at = dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()
    index: dict[str, Any] = {
        "generated_at_utc": generated_at,
        "base_url": base_url,
        "policy": "Shallow HTTP index only; no CT chunks, archives, TIFF stacks, or model weights downloaded.",
        "samples": [],
    }

    for sample_row in list_url(base_url, timeout):
        if sample_filter and sample_row["name"] not in sample_filter:
            continue
        sample_url = join_url(base_url, sample_row["href"])
        sample: dict[str, Any] = {
            "sample_id": sample_row["name"],
            "url": sample_url,
            "listed_date": sample_row["date"],
            "categories": {},
            "top_level_files": [],
        }
        try:
            category_rows = list_url(sample_url, timeout)
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as exc:
            sample["error"] = repr(exc)
            index["samples"].append(sample)
            continue

        for category_row in category_rows:
            if category_row["is_dir"] != "true":
                sample["top_level_files"].append(
                    {
                        "name": category_row["name"],
                        "url": join_url(sample_url, category_row["href"]),
                        "size": category_row["size"],
                        "date": category_row["date"],
                        "kind": classify_artifact(category_row["name"], category_row["href"]),
                    }
                )
                continue
            category_url = join_url(sample_url, category_row["href"])
            category_name = category_row["name"]
            category: dict[str, Any] = {"url": category_url, "entries": []}
            try:
                entries = list_url(category_url, timeout)
            except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as exc:
                category["error"] = repr(exc)
                sample["categories"][category_name] = category
                continue

            for entry in entries:
                entry_url = join_url(category_url, entry["href"])
                item: dict[str, Any] = {
                    "name": entry["name"],
                    "url": entry_url,
                    "size": entry["size"],
                    "date": entry["date"],
                    "kind": classify_artifact(entry["name"], entry["href"]),
                }
                if category_name == "volumes" and item["kind"] == "zarr":
                    item["scan"] = parse_volume_name(entry["name"])
                    item["zarr"] = summarize_zarr(entry_url, timeout)
                    if check_zarr:
                        item["warnings"] = check_zarr_entry(item)
                elif category_name == "volumes":
                    item["scan"] = parse_volume_name(entry["name"])
                elif (
                    include_segment_details
                    and category_name == "segments"
                    and item["kind"] == "directory"
                    and item["name"] != "raw"
                ):
                    item["segment"] = summarize_segment(entry_url, timeout)
                category["entries"].append(item)
            sample["categories"][category_name] = category
        index["samples"].append(sample)
    return index


def write_markdown(index: dict[str, Any], output: Path) -> None:
    lines = [
        "# Vesuvius Public Data Shallow Index",
        "",
        f"Generated UTC: `{index['generated_at_utc']}`",
        "",
        f"Base URL: `{index['base_url']}`",
        "",
        f"Policy: {index['policy']}",
        "",
        "## Samples",
        "",
    ]
    for sample in index["samples"]:
        lines.append(f"### {sample['sample_id']}")
        lines.append("")
        lines.append(f"- URL: {sample['url']}")
        lines.append(f"- Listed date: {sample.get('listed_date') or 'unknown'}")
        if sample.get("top_level_files"):
            names = ", ".join(f"`{item['name']}`" for item in sample["top_level_files"])
            lines.append(f"- Top-level files: {names}")
        for category_name, category in sample.get("categories", {}).items():
            entries = category.get("entries", [])
            kinds: dict[str, int] = {}
            for entry in entries:
                kinds[entry["kind"]] = kinds.get(entry["kind"], 0) + 1
            kind_text = ", ".join(f"{key}: {value}" for key, value in sorted(kinds.items())) or "none"
            lines.append(f"- {category_name}: {len(entries)} entries ({kind_text})")
            if category_name == "volumes":
                for entry in entries:
                    if entry["kind"] not in {"zarr", "zarr_zip"}:
                        continue
                    detail = f"  - `{entry['name']}`"
                    if entry.get("size"):
                        detail += f" ({entry['size']})"
                    zarr = entry.get("zarr", {})
                    arrays = zarr.get("arrays", []) if isinstance(zarr, dict) else []
                    if arrays:
                        first = arrays[0]
                        detail += f"; level `{first.get('path')}` shape `{first.get('shape')}`, chunks `{first.get('chunks')}`, dtype `{first.get('dtype')}`"
                        if first.get("chunk_count"):
                            detail += f", chunks `{first.get('chunk_count')}`"
                    scan = entry.get("scan", {})
                    if scan:
                        distance = scan.get("distance_m")
                        distance_text = "unknown" if distance is None else str(distance)
                        detail += (
                            f"; parsed `{scan.get('voxel_size_um')}` um, "
                            f"`{distance_text}` m, `{scan.get('energy_kev')}` keV"
                        )
                    if entry.get("warnings"):
                        detail += f"; warnings `{len(entry['warnings'])}`"
                    lines.append(detail)
            if category_name == "segments":
                detailed = [
                    entry
                    for entry in entries
                    if isinstance(entry.get("segment"), dict) and entry["segment"].get("entry_count") is not None
                ]
                for entry in detailed[:16]:
                    segment = entry["segment"]
                    details = f"  - `{entry['name']}`: {segment.get('entry_count')} entries"
                    if segment.get("area_cm2.txt"):
                        details += f", area `{segment.get('area_cm2.txt')}` cm^2"
                    lines.append(details)
        lines.append("")
    summary = index.get("summary")
    if isinstance(summary, dict):
        lines.extend(
            [
                "## Summary",
                "",
                f"- Samples: {summary.get('sample_count', 0)}",
                f"- OME-Zarr roots: {summary.get('zarr_root_count', 0)}",
                f"- OME-Zarr zip archives: {summary.get('zarr_archive_count', 0)}",
                f"- Segment directories: {summary.get('segment_directory_count', 0)}",
            ]
        )
        warnings = summary.get("warnings", {})
        if warnings:
            warning_text = ", ".join(f"`{key}`: {value}" for key, value in warnings.items())
            lines.append(f"- QA warnings: {warning_text}")
        else:
            lines.append("- QA warnings: none")
        lines.append("")

    comparison = index.get("comparison")
    if isinstance(comparison, dict):
        lines.extend(["## Comparison", ""])
        labels = [
            ("samples_added", "Samples added"),
            ("samples_removed", "Samples removed"),
            ("volumes_added", "Volumes added"),
            ("volumes_removed", "Volumes removed"),
            ("segments_added", "Segments added"),
            ("segments_removed", "Segments removed"),
        ]
        for key, label in labels:
            values = comparison.get(key, [])
            if values:
                rendered = ", ".join(f"`{value}`" for value in values[:32])
                if len(values) > 32:
                    rendered += f", ... ({len(values)} total)"
            else:
                rendered = "none"
            lines.append(f"- {label}: {rendered}")
        lines.append("")
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL)
    parser.add_argument("--json-out", type=Path, default=Path("reports/data_index.json"))
    parser.add_argument("--md-out", type=Path, default=Path("reports/data_index.md"))
    parser.add_argument("--sample", action="append", help="Sample ID to include. May be repeated.")
    parser.add_argument(
        "--segment-details",
        action="store_true",
        help="Also inspect one shallow level inside segment directories and small metadata files.",
    )
    parser.add_argument(
        "--check-zarr",
        action="store_true",
        help="Emit basic QA warnings for indexed OME-Zarr volume roots.",
    )
    parser.add_argument(
        "--compare-json",
        type=Path,
        help="Compare the new index against a previous JSON index snapshot.",
    )
    parser.add_argument("--timeout", type=float, default=20.0)
    args = parser.parse_args()

    sample_filter = set(args.sample) if args.sample else None
    index = build_index(args.base_url, args.timeout, sample_filter, args.segment_details, args.check_zarr)
    index["summary"] = index_summary(index)
    if args.compare_json:
        previous = json.loads(args.compare_json.read_text(encoding="utf-8"))
        index["comparison"] = compare_indexes(previous, index)
    args.json_out.parent.mkdir(parents=True, exist_ok=True)
    args.md_out.parent.mkdir(parents=True, exist_ok=True)
    args.json_out.write_text(json.dumps(index, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    write_markdown(index, args.md_out)
    print(f"Wrote {args.json_out}")
    print(f"Wrote {args.md_out}")
    print(f"Indexed {len(index['samples'])} samples")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
