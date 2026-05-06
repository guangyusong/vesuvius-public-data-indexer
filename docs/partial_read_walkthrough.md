# Choosing a Safe First OME-Zarr Partial Read

This walkthrough uses the public data indexer output to choose one small,
reproducible OME-Zarr read without downloading a full scroll volume.

## 1. Build or Open an Index

Use the checked-in PHerc0332 example:

```bash
sed -n '1,120p' examples/data_index_PHerc0332.md
```

Or regenerate it:

```bash
python3 scripts/build_data_index.py \
  --sample PHerc0332 \
  --segment-details \
  --check-zarr \
  --json-out examples/data_index_PHerc0332.json \
  --md-out examples/data_index_PHerc0332.md
```

## 2. Pick a Sample

PHerc0332 is a good first smoke-test sample because the current shallow index
shows:

- one photo entry,
- two segment directories,
- four OME-Zarr volume roots,
- two large Zarr zip archives that should not be downloaded casually.

This gives enough structure to test the tooling while avoiding blind archive
downloads.

## 3. Pick a Volume

The example uses the first indexed PHerc0332 OME-Zarr root:

```text
20231027191953-3.240um-53keV-masked.zarr
```

The index reports its downsampled arrays. The coarsest level is array `5`:

```text
shape [717, 295, 295], chunks [128, 128, 128], chunk count 54
```

Reading one chunk from level `5` is enough to validate partial access while
keeping the transfer small.

## 4. Run the Smoke Read

```bash
python3 scripts/smoke_read_zarr_chunk.py \
  --index-json examples/data_index_PHerc0332.json \
  --sample PHerc0332 \
  --json-out reports/zarr_chunk_smoke_PHerc0332_$(date -u +%F).json
```

Default behavior:

- chooses the first indexed Zarr volume for the sample,
- chooses the coarsest indexed array level,
- fetches chunk coordinate `0,0,0`,
- computes byte count, SHA-256, min, max, and mean,
- writes only the JSON report,
- does not save raw chunk bytes.

## 5. Verify the Result

The 2026-05-06 smoke report fetched:

```text
https://data.aws.ash2txt.org/samples/PHerc0332/volumes/20231027191953-3.240um-53keV-masked.zarr/5/0/0/0
```

Recorded stats:

```text
byte_count: 2097152
min: 0
max: 246
mean: 24.257693767547607
sha256: 2937c5757dbd67644f7efac9404a7606d6df75fb4093b9701e23ce15ec704125
```

This proves that the local workspace can discover an official public OME-Zarr
volume, choose a bounded partial-read target from metadata, fetch one chunk, and
record a reproducible smoke-test artifact without storing CT data.
