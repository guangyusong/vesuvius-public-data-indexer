# Package Manifest

Timestamp UTC: 2026-05-06T06:50:00Z

Purpose: record the exact local artifact set for the current monthly
progress-prize candidate before choosing a public PR or standalone repository
route.

The manifest file itself is intentionally excluded from the hash list because
editing the list changes its own hash.

## Files and SHA-256

```text
d17e0961e77c423bfeddcac13759049a45b356d98c0889ae8e60a9915586d9a0  packaging/create_standalone_package.py
a110994f49dfa6989d63da8f7cb56ce846b48a6bb99dbad021085b1cf5434e33  README.md
a97ba1a247741eb98cdc10ed49bbca2936b36464743ff1ae2e7a327c98227b29  scripts/build_data_index.py
b6d2ed431bf4547f635d5a09834f9328a6592863a7d3b94a31d85c0cee97aea7  scripts/smoke_read_zarr_chunk.py
0b26df92f37a3334a202211a3974bd0b8cf8208164a430acd02da629902e2bde  scripts/verify_submission_package.py
f158fe03ac3ad7df69624f689d0da639ba78dfe91e6f7b6aa2f94cd6b87ce640  docs/data_indexer.md
6e4786390f2f5600d9c194c8ecfb679b21939da4ebdd3e489119f1366ec2e49e  docs/data_index_json_fields.md
08f06d3884edd9fb9a3eca295d8545e86dcb9ab9f6491bc8109f5c06b67850dd  docs/partial_read_walkthrough.md
86957fb7726f083848dcbf888cbdfbfb3b27bf2000e7c24a1fd4d0c0d3f367d2  examples/data_index_PHerc0332.json
8d3773335303e4ddf2921693c1c0c63f9fbcb090bad81e0a487b8cfeb196b46d  examples/data_index_PHerc0332.md
4026fac9839123794752a93beb813bbfbe085211c61549c613efc843cfb35c30  tests/test_build_data_index.py
ad725b994178df57b8ea3fcbe1813b98666c96e7875ff9e8bd6b19b026a7fd97  tests/test_smoke_read_zarr_chunk.py
c27ae25ccd8ea1086e3a50133639a60c0fc422a6d8091231c7c68e32fe1e5f47  tests/test_verify_submission_package.py
815b0785e195a51bf33c9d55b071eab236dfc5160c6cf75631e6db39a212124e  reports/2026-05-06_submission_draft_data_indexer.md
2231d42154bc111d6ba291193d591992257f95b916265141fe20390fe836e8c2  reports/2026-05-06_progress_prize_candidate_data_indexer.md
e7ccb78af01f5bb998f5d9645e037fee9dc68d94121a4e1b94d49f6094178a02  reports/2026-05-06_upstream_placement_note.md
53afeaac8fe431fccfcd81af46037004ab60a70f43568d298450a3d496298765  reports/2026-05-06_villa_pr_draft.md
c82ed9230f52c2d12049af638864edc9ed770e322119547b6006668836163898  reports/2026-05-06_completion_audit.md
8befdd10ed3d545ac92f29b2a77ff5b24c91c42341240f071931987076515022  reports/data_index_2026-05-06.json
0986077a457eda0987ac7c90fe03c03c99933c1dd895dbf2b280464e5e3daf8a  reports/data_index_2026-05-06.md
3dd9c8d06a2087c89b49582f7d149a7ed3f7a09bcf5ea826eda9596cd0eb0ca9  reports/zarr_chunk_smoke_PHerc0332_2026-05-06.json
```

## Verification Status

- Local Git snapshot:
  `225feea8540670c6651e7070289e140575cf62f0`
  (`Package Vesuvius data indexer candidate`).
- Current local HEAD after report metadata update:
  `c68f65371a595994f65333dbbb5002e3b7ce3a97`
  (`Record local package commit in reports`).
- Unit tests: `python3 -m unittest discover -s tests -v` passed 13 tests.
- Package verifier: `python3 scripts/verify_submission_package.py` passed.
- Standalone package generation:
  `python3 packaging/create_standalone_package.py --out-dir dist/vesuvius-public-data-indexer-2026-05-06`
  succeeded.
- Copied tests inside `dist/vesuvius-public-data-indexer-2026-05-06` passed 12
  tests.
- Copied package verifier inside `dist/vesuvius-public-data-indexer-2026-05-06`
  passed.
- Copied smoke-read helper inside `dist/vesuvius-public-data-indexer-2026-05-06`
  fetched one PHerc0332 chunk into memory and wrote `/tmp/standalone_smoke.json`.
- Raw data/model check: `find data models -type f ! -name .gitkeep -print`
  returned no files.
- Smoke-read output records stats only; no raw chunk bytes were written.
- Public repository created after the original local manifest:
  `https://github.com/guangyusong/vesuvius-public-data-indexer`.

## Public URL Status

Available:

```text
https://github.com/guangyusong/vesuvius-public-data-indexer
```

A focused `ScrollPrize/villa` PR remains optional.
