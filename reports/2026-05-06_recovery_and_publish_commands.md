# Recovery and Publish Commands

Timestamp UTC: 2026-05-06T06:42:25Z

## Current Local Git State

Current local HEAD:

```bash
git rev-parse HEAD
```

Recent inspected commits before this report update:

```text
ccb7cd7 Record current submission publishing blocker
0e70f1b Add progress prize form draft
ce23556 Add submission package verifier
```

## Bundle

Local bundle:

```text
dist/vesuvius-2026-data-indexer-2026-05-06.bundle
```

The bundle was verified with:

```bash
git bundle verify dist/vesuvius-2026-data-indexer-2026-05-06.bundle
```

It records a complete history for `main` and `HEAD`.

## Recover From Bundle

```bash
git clone dist/vesuvius-2026-data-indexer-2026-05-06.bundle /tmp/vesuvius-bundle-check
cd /tmp/vesuvius-bundle-check
python3 -m unittest discover -s tests -v
```

This recovery test passed 10 tests before the package verifier was added; rerun
`python3 scripts/verify_submission_package.py` after cloning the current bundle.
Current fresh-clone verification passes the package verifier and 13 unit tests.

## Publishing Status

The connected GitHub app could read public repositories but could not create a
branch in public fork `guangyusong/villa` during the original VM run:

```text
403 Resource not accessible by integration
```

The standalone helper project has since been published here:

```text
https://github.com/guangyusong/vesuvius-public-data-indexer
```

## Publish As Standalone Repository

The public repository already exists. If it needs to be republished from the
bundle, push to:

```bash
scripts/publish_bundle_to_github.sh \
  git@github.com:guangyusong/vesuvius-public-data-indexer.git
```

After pushing, use the repository URL in
`reports/2026-05-06_submission_draft_data_indexer.md`.

## Publish As ScrollPrize/villa PR

Use the PR draft:

```text
reports/2026-05-06_villa_pr_draft.md
```

Recommended scope is docs-first:

- documentation near `scrollprize.org/docs/02_data.md`,
- helper scripts as examples or lightweight utility scripts,
- no initial change to installed `vesuvius` package entry points.

The local package files can be copied from this repository or from the
standalone bundle clone.
