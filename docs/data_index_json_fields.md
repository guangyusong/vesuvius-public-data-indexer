# Data Index JSON Field Reference

This is a field reference for JSON produced by `scripts/build_data_index.py`.
It is intentionally lightweight rather than a formal JSON Schema.

## Root

- `generated_at_utc`: ISO-8601 timestamp for the index run.
- `base_url`: public samples base URL used by the run.
- `policy`: human-readable safety statement for what the indexer reads and
  avoids.
- `samples`: list of sample objects.
- `summary`: aggregate counts and warning totals, present in CLI output.
- `comparison`: snapshot comparison block, present only when `--compare-json` is
  used.

## Sample Object

- `sample_id`: public sample ID, for example `PHerc0332`.
- `url`: sample browser URL.
- `listed_date`: date string reported by the public browser.
- `top_level_files`: shallow files directly under the sample root.
- `categories`: mapping from category name to category object.
- `error`: optional error string if the sample could not be listed.

Known category names include:

- `photos`
- `segments`
- `volumes`
- `representations`

## Category Object

- `url`: category browser URL.
- `entries`: list of artifact entries.
- `error`: optional error string if the category could not be listed.

## Artifact Entry

- `name`: entry name from the browser listing.
- `url`: entry URL.
- `size`: size string from the browser listing, or `-` for directories.
- `date`: date string from the browser listing.
- `kind`: normalized kind.

Known `kind` values:

- `zarr`
- `zarr_zip`
- `archive`
- `metadata`
- `image`
- `directory`
- `file`

Volume entries may also include:

- `scan`: parsed scan metadata from filename.
- `zarr`: OME-Zarr metadata summary for `kind == "zarr"`.
- `warnings`: QA warning strings when `--check-zarr` is enabled.

Segment directory entries may also include:

- `segment`: shallow segment summary when `--segment-details` is enabled.

## Scan Object

- `scan_id`: 14-digit scan timestamp parsed from the filename.
- `voxel_size_um`: voxel size in micrometers, parsed as a float.
- `distance_m`: source/sample distance in meters, parsed as a float, or `null`
  for legacy filenames that omit it.
- `energy_kev`: beam energy in keV, parsed as a float.
- `suffix`: remaining filename suffix before `.zarr` or `.zarr.zip`.
- `is_masked`: boolean inferred from `suffix`.

## Zarr Object

- `url`: OME-Zarr root URL.
- `zgroup`: parsed `.zgroup` JSON when available.
- `zattrs_keys`: sorted top-level keys from `.zattrs`.
- `multiscale_count`: number of `multiscales` objects in `.zattrs`.
- `multiscale_paths`: dataset paths listed in the first multiscale object.
- `top_level_dirs`: first top-level directories listed under the Zarr root.
- `arrays`: list of array summaries.

## Array Summary

- `path`: Zarr array path, usually `0`, `1`, `2`, and so on.
- `shape`: array shape from `.zarray`.
- `chunks`: chunk shape from `.zarray`.
- `dtype`: dtype from `.zarray`.
- `compressor`: compressor ID from `.zarray`, or `null`.
- `chunk_grid`: estimated chunk grid from `shape` and `chunks`.
- `chunk_count`: product of `chunk_grid`.
- `voxel_count`: product of `shape`.

## Segment Summary

- `url`: segment directory URL.
- `entry_count`: number of shallow entries.
- `entry_kinds`: counts by normalized artifact kind.
- `files`: shallow non-directory entries, capped to 32.
- `meta.json`: parsed JSON when present and valid, otherwise a truncated text
  preview.
- `area_cm2.txt`: truncated text value when present.
- `author.txt`: truncated text value when present.
- `error`: optional error string if the segment directory could not be listed.

## Summary Object

- `sample_count`: number of indexed samples.
- `zarr_root_count`: number of OME-Zarr roots.
- `zarr_archive_count`: number of `.zarr.zip` archives.
- `segment_directory_count`: number of segment directory entries.
- `warnings`: mapping from warning string to count.

## Comparison Object

- `previous_generated_at_utc`: timestamp from the previous index.
- `current_generated_at_utc`: timestamp from the current index.
- `samples_added`: sample IDs present only in the current index.
- `samples_removed`: sample IDs present only in the previous index.
- `volumes_added`: `sample/category/name` keys present only in the current
  index.
- `volumes_removed`: `sample/category/name` keys present only in the previous
  index.
- `segments_added`: segment keys present only in the current index.
- `segments_removed`: segment keys present only in the previous index.
