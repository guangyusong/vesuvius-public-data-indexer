# Draft PR: ScrollPrize/villa

## Title

Add safe public data indexing and OME-Zarr partial-read walkthrough

## Summary

Adds a small, standard-library data onboarding workflow for the public Vesuvius
sample browser:

- a shallow public data indexer that reads only HTML directory listings and tiny
  OME-Zarr metadata files,
- JSON and Markdown output for reports, diffs, and downstream tools,
- basic OME-Zarr QA warnings,
- snapshot comparison with `--compare-json`,
- a bounded one-chunk OME-Zarr smoke read that writes stats/hash only,
- a package verifier for required files, no-raw-data policy, output summaries,
  and tests,
- PHerc0332 example output and documentation.

## Why

The public data repository is large and actively changing. The existing data
docs correctly explain that OME-Zarr supports streaming and partial reads, but
new contributors still need a safe, reproducible first workflow before choosing
a sample or downloading anything large.

This PR is intended to help contributors answer:

- Which sample IDs are currently visible?
- Which samples have volumes, segments, photos, or representations?
- Which OME-Zarr roots exist and what are their shape/chunk/dtype metadata?
- Which archives are too large to download casually?
- Can I verify one partial read without saving raw CT data?

## Safety

The indexer intentionally avoids:

- CT chunks during indexing,
- `.zarr.zip` archives,
- TIFF stacks,
- model weights,
- prediction outputs,
- extracted volumes,
- raw chunk bytes on disk.

The smoke-read helper fetches one chunk into memory, computes byte count,
SHA-256, min, max, and mean, then writes only a small JSON report.

## Suggested Placement

Docs-first placement is recommended:

- a docs page near `scrollprize.org/docs/02_data.md` and
  `scrollprize.org/docs/02_data_browser.mdx`,
- helper scripts as examples or a lightweight utility folder,
- no change to the installed `vesuvius` package API initially.

This keeps integration risk low and lets maintainers decide later whether live
public-sample indexing belongs in the `vesuvius` package.

## Validation

Ran locally from the standalone workspace:

```bash
python3 -m unittest discover -s tests -v
python3 scripts/verify_submission_package.py
```

Result:

```text
Ran 13 tests
OK
```

Generated PHerc0332 example:

```bash
python3 scripts/build_data_index.py \
  --sample PHerc0332 \
  --segment-details \
  --check-zarr \
  --json-out examples/data_index_PHerc0332.json \
  --md-out examples/data_index_PHerc0332.md
```

Smoke-read command:

```bash
python3 scripts/smoke_read_zarr_chunk.py \
  --index-json examples/data_index_PHerc0332.json \
  --sample PHerc0332 \
  --json-out reports/zarr_chunk_smoke_PHerc0332_2026-05-06.json
```

Smoke-read result:

```text
Fetched 2,097,152 bytes into memory
Raw bytes written to disk: no
SHA-256: 2937c5757dbd67644f7efac9404a7606d6df75fb4093b9701e23ce15ec704125
```

## Notes

- This does not attempt ink detection or text claims.
- This does not use labels or train models.
- This is a safe onboarding/data QA contribution, not a reading result.
