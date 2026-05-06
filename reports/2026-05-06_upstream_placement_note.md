# Upstream Placement Note: Public Data Indexer

Timestamp UTC: 2026-05-06T06:35:00Z

## Context Checked

Repository: https://github.com/ScrollPrize/villa

Relevant observed paths:

- `README.md`
  - describes `villa` as containing scroll tools, libraries, website, data
    processing scripts, and more.
- `scrollprize.org/docs/02_data.md`
  - documents the current public data organization and states that OME-Zarr is
    primary because it supports streaming and partial reads.
- `scrollprize.org/docs/02_data_browser.mdx`
  - wraps the unified sample browser.
- `scrollprize.org/docs/02_data_segments.md`
  - documents segment data.
- `scrollprize.org/docs/02_data_datasets.md`
  - documents curated bundles.
- `vesuvius/README.md`
  - describes the installable Python library for accessing CT data, training,
    inference, rendering, proofreading, and other workflows.
- `vesuvius/docs/accessing_data.md`
  - documents current `vesuvius` package data access, packaged YAML listings,
    `Volume`, and `Cube`.
- `vesuvius/src/vesuvius/scripts/`
  - existing package script location.
- `vesuvius/pyproject.toml`
  - current package entry points are for installed `vesuvius.*` commands.

Existing issue/PR context observed earlier:

- Issue #199 tracks outdated website/docs information.
- No open issue or PR was found specifically for a public data indexer,
  OME-Zarr metadata snapshot diff, or shallow sample inventory helper.

## Placement Options

### Option A: Docs-first PR to `scrollprize.org/docs`

Add a documentation page or section that describes:

- how to build a shallow public data index,
- how to interpret OME-Zarr shape/chunk metadata,
- how to avoid large archive downloads,
- how to perform a bounded first partial read.

Attach or link the standard-library helper scripts as examples.

Pros:

- Lowest integration risk.
- Directly improves onboarding near the existing data docs and browser.
- Avoids changing the installed `vesuvius` package API.
- Fits issue #199 if framed as data-doc improvement and safe onboarding.

Cons:

- Less discoverable from `pip install vesuvius`.
- Scripts may remain examples instead of maintained CLI entry points.

### Option B: Add package CLI entry points under `vesuvius`

Integrate the indexer into `vesuvius/src/vesuvius/scripts/` or a new
`vesuvius.data` utility module and expose a command such as:

```text
vesuvius.index_public_data
vesuvius.smoke_read_zarr_chunk
```

Pros:

- Aligns with `vesuvius` as the official Python data-access package.
- Easier for users who already install `vesuvius`.
- Could later use existing package abstractions for remote Zarr access.

Cons:

- Higher integration burden.
- The package already has data-listing mechanisms based on packaged YAML files;
  this helper indexes the newer web-browsable sample repository directly.
- Adds CLI surface and tests to a larger active package.

### Option C: Standalone progress-prize submission first

Submit the local artifact as a small standalone tool and use feedback to decide
whether to upstream later.

Pros:

- Fastest path to a technically valid monthly progress submission.
- Keeps scope narrow and reproducible.
- Avoids waiting on upstream review before submission.

Cons:

- Needs a public repository or PR URL before final submission.
- Community adoption is weaker without upstream placement.

## Recommendation

Use a docs-first PR or standalone public repository as the next step, not a
direct `vesuvius` package integration.

Reasoning:

- The current artifact is an onboarding/QA/reporting tool, not a model or core
  data loader.
- It uses only HTTP listings and tiny metadata reads, which fits documentation
  examples well.
- `vesuvius` already has a package-level data access story; integrating there
  should happen only after maintainers confirm that live public-sample indexing
  belongs in the package rather than docs.
- A docs-first PR can reference the existing data browser and OME-Zarr partial
  read rationale in `scrollprize.org/docs/02_data.md`.

## Proposed PR Shape

Title:

```text
Add safe public data indexing and OME-Zarr partial-read walkthrough
```

Scope:

- Add a docs page under `scrollprize.org/docs/` describing shallow indexing and
  safe partial reads.
- Add or link standard-library scripts for:
  - shallow public data indexing,
  - one-chunk OME-Zarr smoke read.
- Include a small PHerc0332 example report.
- Mention that the helper does not download CT chunks, archives, predictions,
  model weights, or raw chunk bytes.

Validation:

```bash
python3 -m unittest discover -s tests -v
python3 scripts/build_data_index.py --sample PHerc0332 --segment-details --check-zarr --json-out examples/data_index_PHerc0332.json --md-out examples/data_index_PHerc0332.md
python3 scripts/smoke_read_zarr_chunk.py --index-json examples/data_index_PHerc0332.json --sample PHerc0332 --json-out reports/zarr_chunk_smoke_PHerc0332_2026-05-06.json
```

## Final Submission Implication

For a monthly progress-prize submission, the weakest remaining item is a public
URL. The strongest next action is either:

1. create a public standalone repository with the current package and submit
   that URL, or
2. open a focused docs-first PR to `ScrollPrize/villa` and submit the PR URL.

The PR route is preferable if the goal is community adoption; the standalone
route is preferable if the immediate goal is minimizing dependency on maintainer
review.
