# Progress Prize Form Answers Draft

Timestamp UTC: 2026-05-06T07:05:00Z

Official context checked: https://scrollprize.org/prizes

The official page lists the next monthly progress-prize deadline as 11:59pm
Pacific, May 31, 2026. The page says progress prize submissions are evaluated
for problem identification/solution, documentation, and technical integration.

## Submission Title

Vesuvius Public Data Indexer and OME-Zarr Partial-Read Smoke Test

## Public Link

Placeholder:

```text
<PUBLIC_REPOSITORY_OR_PR_URL>
```

Current local handoff:

```text
Current HEAD: run `git rev-parse HEAD`
Bundle: dist/vesuvius-2026-data-indexer-2026-05-06.bundle
```

## Short Description

This is a small standard-library Python toolset for safely discovering released
Vesuvius Challenge public samples before large downloads or GPU work. It builds
JSON and Markdown reports from the public sample browser, inspects only tiny
OME-Zarr metadata files, records sample/volume/segment availability, estimates
chunk counts, flags basic metadata warnings, compares snapshots, and includes a
bounded one-chunk OME-Zarr smoke read that writes only byte statistics and a
SHA-256 hash.

## Problem Identification and Solution

The public data repository is large and changes over time. New contributors need
a safe first workflow to answer:

- which sample IDs are currently available,
- which samples have volumes, segments, photos, or representations,
- which OME-Zarr roots and large archives exist,
- what native and downsampled shape/chunk/dtype metadata look like,
- whether one bounded partial read works before committing storage or compute.

The solution is a reproducible indexer plus a smoke-read helper:

- `scripts/build_data_index.py`
- `scripts/smoke_read_zarr_chunk.py`
- `scripts/verify_submission_package.py`

## Demonstration

Demonstrated PHerc0332 example:

- `examples/data_index_PHerc0332.json`
- `examples/data_index_PHerc0332.md`

Demonstrated full index:

- `reports/data_index_2026-05-06.json`
- `reports/data_index_2026-05-06.md`

Demonstrated smoke read:

- `reports/zarr_chunk_smoke_PHerc0332_2026-05-06.json`

The smoke read fetched one coarsest-level PHerc0332 Zarr chunk into memory:

```text
https://data.aws.ash2txt.org/samples/PHerc0332/volumes/20231027191953-3.240um-53keV-masked.zarr/5/0/0/0
```

It wrote only:

```text
byte_count: 2097152
sha256: 2937c5757dbd67644f7efac9404a7606d6df75fb4093b9701e23ce15ec704125
min/max/mean: 0 / 246 / 24.257693767547607
```

No raw chunk bytes were written to disk.

## Advantages Over Existing Workflow

- Produces a reproducible machine-readable snapshot instead of requiring manual
  browsing.
- Helps avoid accidental `.zarr.zip` or full-volume downloads.
- Emits Markdown reports suitable for experiment logs and pull requests.
- Makes public data changes diffable with `--compare-json`.
- Requires no installed Vesuvius package, no GPU, and no non-standard Python
  dependencies.
- Provides a bounded first partial-read path using official public OME-Zarr
  data.

## Documentation

Documentation files:

- `README.md`
- `docs/data_indexer.md`
- `docs/data_index_json_fields.md`
- `docs/partial_read_walkthrough.md`
- `reports/2026-05-06_submission_draft_data_indexer.md`
- `reports/2026-05-06_completion_audit.md`
- `reports/2026-05-06_recovery_and_publish_commands.md`

## Usage Examples

Run tests:

```bash
python3 -m unittest discover -s tests -v
```

Run package verifier:

```bash
python3 scripts/verify_submission_package.py
```

Build single-sample example:

```bash
python3 scripts/build_data_index.py \
  --sample PHerc0332 \
  --segment-details \
  --check-zarr \
  --json-out examples/data_index_PHerc0332.json \
  --md-out examples/data_index_PHerc0332.md
```

Run bounded partial-read smoke test:

```bash
python3 scripts/smoke_read_zarr_chunk.py \
  --index-json examples/data_index_PHerc0332.json \
  --sample PHerc0332 \
  --json-out reports/zarr_chunk_smoke_PHerc0332_$(date -u +%F).json
```

Build full public index:

```bash
python3 scripts/build_data_index.py \
  --segment-details \
  --check-zarr \
  --json-out reports/data_index_$(date -u +%F).json \
  --md-out reports/data_index_$(date -u +%F).md
```

Compare against prior snapshot:

```bash
python3 scripts/build_data_index.py \
  --segment-details \
  --check-zarr \
  --compare-json reports/data_index_2026-05-06.json \
  --json-out reports/data_index_$(date -u +%F).json \
  --md-out reports/data_index_$(date -u +%F).md
```

## Technical Integration

Inputs:

- public HTTP sample browser,
- OME-Zarr `.zattrs`, `.zgroup`, and `.zarray` metadata,
- one public OME-Zarr chunk for the smoke read.

Outputs:

- JSON index,
- Markdown index,
- JSON smoke-read report,
- JSON-compatible summary and comparison fields.

The tool accepts standard community OME-Zarr/Zarr layout conventions and keeps
outputs stable for downstream scripts, notebooks, CI, or documentation checks.

## System Requirements

- Python 3.10+.
- No Python dependencies outside the standard library.
- Network access to `https://data.aws.ash2txt.org/samples/`.
- No GPU required.

## Safety and Data Policy

The indexer does not download:

- full CT volumes,
- `.zarr.zip` archives,
- TIFF stacks,
- model weights,
- generated predictions,
- extracted volumes.

The smoke-read helper fetches one chunk into memory and writes only metadata and
byte statistics. It does not write raw chunk bytes.

## Hallucination and Leakage Notes

This contribution does not perform ink detection, text recognition, title
discovery, or letter claims. It does not train models and does not use labels.
There is no text hallucination pathway in the submitted tool.

## Validation

Current validation command:

```bash
python3 scripts/verify_submission_package.py
```

Current verifier output:

```text
OK: required files present: 23
OK: no forbidden raw data/model artifacts found
OK: full index summary matches expected 2026-05-06 snapshot
OK: PHerc0332 example index matches expected sample/volume counts
OK: smoke-read report matches expected byte count and hash
OK: unit tests passed
OK: submission package verification passed
```

Unit tests:

```text
Ran 13 tests
OK
```

## License

Recommended standalone license: MIT.

If submitted as a `ScrollPrize/villa` PR, use the repository's existing license
and maintainer preference.

## Other Notes

The current package is locally complete and verified. The only missing final
submission field is the public URL.
