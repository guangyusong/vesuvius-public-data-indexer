# Submission Draft: Vesuvius Public Data Indexer

Timestamp UTC: 2026-05-06T06:25:00Z

## Title

Vesuvius Public Data Indexer and OME-Zarr Partial-Read Smoke Test

## Prize Category

Monthly progress prize.

## Summary

This submission provides a standard-library Python CLI that inventories the
current public Vesuvius sample browser without downloading scroll volumes. It
emits JSON and Markdown reports with sample IDs, available photos, segment
directories, OME-Zarr volume roots, archive sizes, parsed scan metadata, array
shape/chunk/dtype metadata, estimated chunk counts, and basic OME-Zarr QA
warnings.

It also includes a bounded partial-read smoke test that selects one chunk from
an indexed OME-Zarr volume, computes byte-level statistics and SHA-256, writes a
small JSON report, and does not store raw CT data.

## Problem

The official public data repository is large and changes over time. A new
contributor can easily waste time or storage by browsing manually or downloading
large archives before understanding what sample, volume, segment, and metadata
options exist.

The contribution addresses this with a reproducible index and smoke-test path:

- discover current sample IDs and available categories,
- inspect OME-Zarr metadata safely,
- estimate chunk counts before data access,
- identify legacy filename metadata gaps,
- compare index snapshots over time,
- demonstrate one safe partial read.

## Files

- `scripts/build_data_index.py`
- `scripts/smoke_read_zarr_chunk.py`
- `scripts/verify_submission_package.py`
- `docs/data_indexer.md`
- `docs/data_index_json_fields.md`
- `docs/partial_read_walkthrough.md`
- `examples/data_index_PHerc0332.json`
- `examples/data_index_PHerc0332.md`
- `tests/test_build_data_index.py`
- `tests/test_smoke_read_zarr_chunk.py`
- `tests/test_verify_submission_package.py`
- `packaging/create_standalone_package.py`
- `reports/2026-05-06_progress_prize_candidate_data_indexer.md`
- `reports/2026-05-06_upstream_placement_note.md`
- `reports/2026-05-06_villa_pr_draft.md`
- `reports/2026-05-06_package_manifest.md`
- `reports/2026-05-06_progress_prize_form_answers.md`
- `reports/data_index_2026-05-06.json`
- `reports/data_index_2026-05-06.md`
- `reports/zarr_chunk_smoke_PHerc0332_2026-05-06.json`

## Reproduction

Local package commit:

```text
225feea8540670c6651e7070289e140575cf62f0
```

Run tests:

```bash
python3 -m unittest discover -s tests -v
```

Run package verifier:

```bash
python3 scripts/verify_submission_package.py
```

Build a full current index:

```bash
python3 scripts/build_data_index.py \
  --segment-details \
  --check-zarr \
  --json-out reports/data_index_$(date -u +%F).json \
  --md-out reports/data_index_$(date -u +%F).md
```

Build the checked-in PHerc0332 example:

```bash
python3 scripts/build_data_index.py \
  --sample PHerc0332 \
  --segment-details \
  --check-zarr \
  --json-out examples/data_index_PHerc0332.json \
  --md-out examples/data_index_PHerc0332.md
```

Run the bounded partial-read smoke test:

```bash
python3 scripts/smoke_read_zarr_chunk.py \
  --index-json examples/data_index_PHerc0332.json \
  --sample PHerc0332 \
  --json-out reports/zarr_chunk_smoke_PHerc0332_$(date -u +%F).json
```

Compare a new index against a previous snapshot:

```bash
python3 scripts/build_data_index.py \
  --segment-details \
  --check-zarr \
  --compare-json reports/data_index_2026-05-06.json \
  --json-out reports/data_index_$(date -u +%F).json \
  --md-out reports/data_index_$(date -u +%F).md
```

## System Requirements

- Python 3.10+.
- No Python dependencies outside the standard library.
- Network access to `https://data.aws.ash2txt.org/samples/`.
- No GPU required.

## Demonstrated Output

Full index on 2026-05-06:

- 7 public sample IDs.
- 24 OME-Zarr roots.
- 4 OME-Zarr zip archives.
- 43 segment directory entries.
- 7 QA warnings, all legacy filenames omitting source distance.

PHerc0332 example:

- 4 OME-Zarr roots.
- 2 OME-Zarr zip archives.
- 2 segment directories.
- 3 QA warnings for source-distance omissions in legacy volume filenames.

Partial-read smoke test:

- Chunk URL:
  `https://data.aws.ash2txt.org/samples/PHerc0332/volumes/20231027191953-3.240um-53keV-masked.zarr/5/0/0/0`
- Bytes fetched into memory: 2,097,152.
- Raw data written to disk: no.
- SHA-256:
  `2937c5757dbd67644f7efac9404a7606d6df75fb4093b9701e23ce15ec704125`
- Byte min/max/mean: 0 / 246 / 24.257693767547607.

## Data and Leakage Notes

- This tool does not attempt ink detection, text recognition, title discovery,
  or letter claims.
- It does not use labels for model training.
- It does not download or store full CT volumes, archives, TIFF stacks, model
  weights, generated predictions, or raw chunk bytes.
- The smoke test reads one public CT-derived Zarr chunk into memory only to
  verify access and record reproducible byte statistics.

## Why This Helps the Community

- Gives new contributors a safe first command before any large downloads.
- Produces reports that can be attached to experiment logs.
- Makes public data changes diffable over time.
- Highlights metadata consistency issues without requiring the full
  `ScrollPrize/villa` build stack.
- Provides a minimal partial-read baseline that future notebooks or OME-Zarr
  loaders can build on.

## Limitations

- The indexer depends on the current browsable HTML directory format.
- It performs shallow inspection only.
- QA warnings are intentionally basic.
- It does not yet visualize chunks or validate physical coordinates beyond
  filename parsing and OME-Zarr metadata presence.
- It is currently packaged as a local workspace artifact, not yet upstreamed or
  released.

## Submission Readiness Assessment

Technically valid as a small progress artifact:

- reproducible code: yes,
- documentation: yes,
- example output: yes,
- tests: yes,
- no large data committed: yes,
- no model or text claims: yes,
- clear community utility: plausible.

Weaknesses before final submission:

- Needs a public repository or PR URL.
- Would benefit from one screenshot or short terminal recording.
- Placement note recommends either a docs-first `ScrollPrize/villa` PR or a
  standalone public repository; the final route still needs to be chosen.
- A standalone repository-ready copy can be generated locally under
  `dist/vesuvius-public-data-indexer-2026-05-06`.
