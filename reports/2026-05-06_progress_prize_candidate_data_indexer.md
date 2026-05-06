# Progress Prize Candidate: Public Data Indexer

Timestamp UTC: 2026-05-06T06:15:00Z

## Candidate

Vesuvius public data indexer and OME-Zarr metadata QA CLI.

Primary files:

- `scripts/build_data_index.py`
- `docs/data_indexer.md`
- `docs/data_index_json_fields.md`
- `examples/data_index_PHerc0332.json`
- `examples/data_index_PHerc0332.md`
- `scripts/smoke_read_zarr_chunk.py`
- `scripts/verify_submission_package.py`
- `docs/partial_read_walkthrough.md`
- `tests/test_build_data_index.py`
- `tests/test_smoke_read_zarr_chunk.py`
- `tests/test_verify_submission_package.py`
- `packaging/create_standalone_package.py`
- `reports/data_index_2026-05-06.json`
- `reports/data_index_2026-05-06.md`
- `reports/zarr_chunk_smoke_PHerc0332_2026-05-06.json`
- `reports/2026-05-06_upstream_placement_note.md`
- `reports/2026-05-06_villa_pr_draft.md`
- `reports/2026-05-06_package_manifest.md`
- `reports/2026-05-06_progress_prize_form_answers.md`

## Hypothesis

A shallow, reproducible, machine-readable public data index will help new
contributors choose useful samples without blind downloads and will make data
changes or metadata issues easier to spot over time.

This is a monthly-progress-prize-shaped contribution because it addresses data
onboarding, documentation, standard OME-Zarr metadata inspection, and safe
workflow design.

## Data Sources

- Base public sample index: https://data.aws.ash2txt.org/samples/
- Official data portal: https://scrollprize.org/data
- Official segment docs: https://scrollprize.org/data_segments
- Official curated dataset docs: https://scrollprize.org/data_datasets
- Official prize page: https://scrollprize.org/prizes
- GitHub repository orientation: https://github.com/ScrollPrize/villa

## Commands Used

Full dated index:

```bash
python3 scripts/build_data_index.py \
  --segment-details \
  --check-zarr \
  --json-out reports/data_index_2026-05-06.json \
  --md-out reports/data_index_2026-05-06.md
```

Checked-in example:

```bash
python3 scripts/build_data_index.py \
  --sample PHerc0332 \
  --segment-details \
  --check-zarr \
  --json-out examples/data_index_PHerc0332.json \
  --md-out examples/data_index_PHerc0332.md
```

Tests:

```bash
python3 -m unittest discover -s tests -v
python3 scripts/verify_submission_package.py
```

Partial-read smoke test:

```bash
python3 scripts/smoke_read_zarr_chunk.py \
  --index-json examples/data_index_PHerc0332.json \
  --sample PHerc0332 \
  --json-out reports/zarr_chunk_smoke_PHerc0332_2026-05-06.json
```

## Outputs

Full index:

- 7 public sample IDs indexed.
- 24 OME-Zarr volume roots indexed.
- 4 OME-Zarr zip archives recorded by size string without download.
- 40 segment directories inspected shallowly.
- 43 segment directories recorded in the summary; 40 non-raw directories
  inspected shallowly.
- 7 QA warnings found; all were older filename patterns that omit source
  distance.
- Snapshot comparison against the previous same-day local index showed no added
  or removed samples, volumes, or segment directories.

Example index:

- PHerc0332 only.
- 4 OME-Zarr volume roots.
- 2 OME-Zarr zip archives.
- 2 segment directories.
- 3 QA warnings for older filename patterns that omit source distance.

Partial-read smoke report:

- Fetched one coarsest-level PHerc0332 Zarr chunk into memory.
- Chunk URL:
  `https://data.aws.ash2txt.org/samples/PHerc0332/volumes/20231027191953-3.240um-53keV-masked.zarr/5/0/0/0`
- Byte count: 2,097,152.
- SHA-256:
  `2937c5757dbd67644f7efac9404a7606d6df75fb4093b9701e23ce15ec704125`
- Byte min/max/mean: 0 / 246 / 24.257693767547607.
- Raw chunk bytes were not written to disk.

## Compute and Cost

- Machine: current local/VM shell.
- GPU: not used.
- Runtime: seconds for single-sample example; about 20 seconds for full shallow
  public index.
- Paid cloud resources: none created.
- Data downloaded: only HTML listings and small metadata files.

## Validation

Unit tests currently cover:

- HTML directory listing parsing,
- new volume filename parsing with source distance,
- legacy volume filename parsing without source distance,
- chunk-grid/chunk-count/voxel-count estimates,
- QA warning behavior for legacy filenames.
- warning aggregation,
- smoke-read chunk URL construction,
- byte-stat generation,
- default coarsest-array selection.
- package verification rejects model-weight artifacts and validates smoke-report
  stats.

Manual checks:

- Reviewed generated Markdown example.
- Confirmed full index contains 7 samples and 24 OME-Zarr roots.
- Confirmed smoke-read report records only metadata/statistics and no raw chunk
  file was written.
- Confirmed reports and examples do not contain CT chunks, archives, TIFFs,
  model weights, or predictions.
- Confirmed `packaging/create_standalone_package.py` creates a repository-ready
  copy under `dist/vesuvius-public-data-indexer-2026-05-06`; tests pass inside
  that copied package.

## Progress Prize Criteria Mapping

- Problem identification and solution: safe discovery of official data without
  expensive or accidental downloads.
- Clear implementation path: standalone Python standard-library CLI.
- Demonstration: checked-in PHerc0332 example and dated full report.
- Documentation: README usage plus `docs/data_indexer.md`.
- Usage examples: full index command and single-sample command.
- Technical integration: consumes public HTTP OME-Zarr metadata; emits JSON and
  Markdown.
- Consistent output formats: deterministic JSON structure plus Markdown summary.
- Modular integration: can be called from shell, notebooks, CI, or future data QA
  scripts.
- Repeated-use workflow: `--compare-json` reports added/removed samples, volumes,
  and segment directories between snapshots.
- Small pipeline baseline: `smoke_read_zarr_chunk.py` demonstrates one safe
  partial-read against indexed OME-Zarr data.

## Gaps Before Submission

- Public repository exists:
  `https://github.com/guangyusong/vesuvius-public-data-indexer`.
- A focused `ScrollPrize/villa` docs PR remains optional.

## Next Action

Use the public repository URL if this is submitted for a monthly progress prize.
