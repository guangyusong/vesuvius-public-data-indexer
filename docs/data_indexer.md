# Vesuvius Public Data Indexer

`scripts/build_data_index.py` is a metadata-only CLI for discovering released
Vesuvius Challenge public samples without downloading scroll volumes.

## Problem

The public data repository is large and changes over time. New contributors need
to answer basic questions before running any expensive download or GPU job:

- Which sample IDs are currently visible?
- Which samples have volumes, segments, photos, or representations?
- Which OME-Zarr roots exist and what are their native shapes/chunks/dtypes?
- Which archives are too large to download casually?
- Which volume filenames expose voxel size, source distance, and beam energy?
- Do the indexed OME-Zarr roots have basic metadata files?

The official browser is useful for humans, but a reproducible JSON/Markdown
index is easier to diff, cite in experiment reports, and feed into downstream
tooling.

## Safety Model

The indexer intentionally performs only shallow HTTP reads:

- browsable HTML directory listings,
- OME-Zarr `.zattrs` and `.zgroup`,
- top-level OME-Zarr `.zarray` files,
- optional small segment metadata such as `meta.json`, `area_cm2.txt`, and
  `author.txt`.

It does not download CT chunks, TIFF stacks, archives, model weights, prediction
images, extracted volumes, or generated datasets.

## Usage

Index all current public samples:

```bash
python3 scripts/build_data_index.py \
  --segment-details \
  --check-zarr \
  --json-out reports/data_index_$(date -u +%F).json \
  --md-out reports/data_index_$(date -u +%F).md
```

Index one sample while developing:

```bash
python3 scripts/build_data_index.py \
  --sample PHerc0332 \
  --segment-details \
  --check-zarr \
  --json-out examples/data_index_PHerc0332.json \
  --md-out examples/data_index_PHerc0332.md
```

The script uses only the Python standard library.

Compare a new index against an earlier snapshot:

```bash
python3 scripts/build_data_index.py \
  --segment-details \
  --check-zarr \
  --compare-json reports/data_index_2026-05-06.json \
  --json-out reports/data_index_$(date -u +%F).json \
  --md-out reports/data_index_$(date -u +%F).md
```

Smoke-read one coarsest-level chunk from an indexed volume:

```bash
python3 scripts/smoke_read_zarr_chunk.py \
  --index-json examples/data_index_PHerc0332.json \
  --sample PHerc0332 \
  --json-out reports/zarr_chunk_smoke_PHerc0332_$(date -u +%F).json
```

This fetches one chunk into memory, computes byte count, SHA-256, min/max, and
mean, then writes only the JSON report. Raw chunk bytes are not saved.

See `docs/partial_read_walkthrough.md` for the sample-selection reasoning.

## Output

The JSON output is intended for tools. The Markdown output is intended for
reports, pull requests, and quick review.

See `docs/data_index_json_fields.md` for a field reference.

Each sample includes:

- `sample_id`, `url`, and listed date,
- shallow top-level files,
- categories such as `photos`, `segments`, `volumes`, and `representations`,
- per-entry URL, size string, date, and artifact kind.

For OME-Zarr volume roots, the index includes:

- parsed scan metadata from filename where possible,
- `.zattrs` and `.zgroup` summary,
- multiscale paths,
- native and downsampled array shape/chunk/dtype,
- estimated chunk grid, chunk count, and voxel count,
- optional QA warnings from `--check-zarr`.

For segment directories with `--segment-details`, the index includes a shallow
entry count, file-kind counts, and small metadata files when available.

When `--compare-json` is used, the output also includes added/removed sample
IDs, volume entries, and segment directories relative to the previous snapshot.

## Example

The checked-in example output is:

- `examples/data_index_PHerc0332.json`
- `examples/data_index_PHerc0332.md`

The example indexes PHerc0332 only. It records 4 OME-Zarr volume roots, 2 Zarr
zip archives, 2 segment directories, and 3 QA warnings for older filenames that
omit source distance.

## Progress-Prize Fit

This tool is shaped as a small monthly progress-prize candidate:

- Problem identification: data discovery and safe sample selection before large
  downloads or GPU runs.
- Demonstration: checked-in PHerc0332 example plus a full dated report under
  `reports/`.
- Documentation: this file and the README command.
- Technical integration: standard JSON and Markdown outputs; standard OME-Zarr
  metadata inputs.
- Modularity: standalone standard-library CLI that can be reused by notebooks,
  CI jobs, or future dataset QA scripts.

It is not yet a complete submission. Stronger packaging would add a public PR or
release URL, maintainer-facing placement notes, and a short terminal recording
or screenshot for easier review.
