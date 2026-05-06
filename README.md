# Vesuvius Public Data Indexer

Metadata-only tooling for safely discovering released Vesuvius Challenge public
samples and smoke-testing one bounded OME-Zarr partial read.

This is an independent helper project, not official Vesuvius Challenge tooling.

The tools are designed for monthly progress-prize submission review and early
contributor onboarding. They use only the Python standard library.

## What This Does

- Builds a shallow JSON/Markdown index from `https://data.aws.ash2txt.org/samples/`.
- Reads only browsable HTML listings and tiny OME-Zarr metadata files.
- Records sample IDs, volume roots, archive size strings, segment directories,
  parsed scan metadata, shape/chunk/dtype metadata, chunk estimates, and QA
  warnings.
- Compares index snapshots over time.
- Smoke-reads one indexed Zarr chunk into memory and writes stats/hash only.

## What This Does Not Do

- Does not download full CT volumes.
- Does not download `.zarr.zip` archives, TIFF stacks, model weights, prediction
  images, or extracted volumes.
- Does not save raw chunk bytes.
- Does not attempt ink detection, text recognition, title discovery, or letter
  claims.

## Quick Start

Run tests:

```bash
python3 -m unittest discover -s tests -v
```

Run the package verifier:

```bash
python3 scripts/verify_submission_package.py
```

Build a single-sample example:

```bash
python3 scripts/build_data_index.py \
  --sample PHerc0332 \
  --segment-details \
  --check-zarr \
  --json-out examples/data_index_PHerc0332.json \
  --md-out examples/data_index_PHerc0332.md
```

Smoke-read one bounded OME-Zarr chunk:

```bash
python3 scripts/smoke_read_zarr_chunk.py \
  --index-json examples/data_index_PHerc0332.json \
  --sample PHerc0332 \
  --json-out reports/zarr_chunk_smoke_PHerc0332_2026-05-06.json
```

Build a full current public index:

```bash
python3 scripts/build_data_index.py \
  --segment-details \
  --check-zarr \
  --json-out reports/data_index_$(date -u +%F).json \
  --md-out reports/data_index_$(date -u +%F).md
```

## Documentation

- `docs/data_indexer.md`
- `docs/data_index_json_fields.md`
- `docs/partial_read_walkthrough.md`
- `reports/2026-05-06_submission_draft_data_indexer.md`
- `reports/2026-05-06_completion_audit.md`

## Demonstrated Outputs

The included 2026-05-06 full index recorded:

- 7 public sample IDs,
- 24 OME-Zarr roots,
- 4 OME-Zarr zip archives,
- 43 segment directory entries,
- 7 QA warnings for legacy filenames omitting source distance.

The included PHerc0332 smoke read fetched one 2,097,152-byte chunk into memory
and wrote only byte statistics and SHA-256.
