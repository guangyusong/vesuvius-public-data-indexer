#!/usr/bin/env python3
"""Smoke-read one OME-Zarr chunk from a Vesuvius public volume.

This script validates partial-read access without storing raw scan data. It
fetches one chunk into memory, computes byte-level statistics, writes a small
JSON report, and discards the chunk bytes.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import urllib.request
from pathlib import Path
from typing import Any


def fetch_bytes(url: str, timeout: float) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "vesuvius-2026-zarr-smoke/0.1"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read()


def select_volume(index: dict[str, Any], sample_id: str, volume_name: str | None) -> dict[str, Any]:
    for sample in index.get("samples", []):
        if sample.get("sample_id") != sample_id:
            continue
        volumes = sample.get("categories", {}).get("volumes", {}).get("entries", [])
        candidates = [entry for entry in volumes if entry.get("kind") == "zarr"]
        if volume_name is None:
            if not candidates:
                raise ValueError(f"sample {sample_id} has no indexed zarr volumes")
            return candidates[0]
        for entry in candidates:
            if entry.get("name") == volume_name:
                return entry
    raise ValueError(f"could not find sample={sample_id} volume={volume_name or '<first zarr>'}")


def select_array(volume: dict[str, Any], array_path: str | None) -> dict[str, Any]:
    arrays = volume.get("zarr", {}).get("arrays", [])
    if not arrays:
        raise ValueError(f"volume {volume.get('name')} has no indexed arrays")
    if array_path is None:
        return arrays[-1]
    for array in arrays:
        if array.get("path") == array_path:
            return array
    raise ValueError(f"could not find array path {array_path} in volume {volume.get('name')}")


def parse_chunk(value: str) -> list[int]:
    parts = value.split(",")
    if len(parts) != 3:
        raise argparse.ArgumentTypeError("chunk must be z,y,x")
    try:
        chunk = [int(part) for part in parts]
    except ValueError as exc:
        raise argparse.ArgumentTypeError("chunk coordinates must be integers") from exc
    if any(coord < 0 for coord in chunk):
        raise argparse.ArgumentTypeError("chunk coordinates must be non-negative")
    return chunk


def chunk_url(volume_url: str, array_path: str, chunk: list[int]) -> str:
    return f"{volume_url.rstrip('/')}/{array_path}/{'/'.join(str(coord) for coord in chunk)}"


def byte_stats(data: bytes) -> dict[str, Any]:
    if not data:
        return {"byte_count": 0, "sha256": hashlib.sha256(data).hexdigest()}
    total = sum(data)
    return {
        "byte_count": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "min": min(data),
        "max": max(data),
        "mean": total / len(data),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--index-json", type=Path, required=True)
    parser.add_argument("--sample", required=True)
    parser.add_argument("--volume", help="Volume name. Defaults to the first indexed zarr volume for the sample.")
    parser.add_argument("--array", dest="array_path", help="Zarr array path. Defaults to the coarsest indexed level.")
    parser.add_argument("--chunk", type=parse_chunk, default=[0, 0, 0], help="Chunk coordinate as z,y,x.")
    parser.add_argument("--json-out", type=Path, required=True)
    parser.add_argument("--timeout", type=float, default=30.0)
    args = parser.parse_args()

    index = json.loads(args.index_json.read_text(encoding="utf-8"))
    volume = select_volume(index, args.sample, args.volume)
    array = select_array(volume, args.array_path)
    url = chunk_url(volume["url"], array["path"], args.chunk)
    data = fetch_bytes(url, args.timeout)
    report = {
        "generated_at_utc": dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat(),
        "policy": "Fetched one Zarr chunk into memory, computed stats, and did not write raw chunk bytes.",
        "index_json": str(args.index_json),
        "sample_id": args.sample,
        "volume_name": volume["name"],
        "volume_url": volume["url"],
        "array": array,
        "chunk": args.chunk,
        "chunk_url": url,
        "stats": byte_stats(data),
    }
    args.json_out.parent.mkdir(parents=True, exist_ok=True)
    args.json_out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"Wrote {args.json_out}")
    print(f"Fetched {report['stats']['byte_count']} bytes from {url}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
