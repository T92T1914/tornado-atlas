# Data contract, version 1

## Provenance

Each download has its original URL, resolved URL, retrieval time, byte count, response metadata, and SHA-256. Hashes show only that the stored bytes have not changed. The unchanged record `ncei:5599610`, labeled California, still reports an Atlantic start.

Each NOAA source revision is imported in one database transaction. An invalid schema, duplicate event ID, incompatible year, or corrupt source rolls back the entire revision. Older revisions remain queryable in the database. Current search selects the latest published revision of each imported annual partition, including removal of records absent from a later revision.

Fetching the same file again does not make it a new source. When `import-ncei` downloads bytes whose URL and SHA-256 match a retrieval in the local log or in the published `web/catalogue/index.json`, the records keep the earliest of those retrieval times. The local snapshot metadata keeps the new fetch time as `refetched_at`. A file whose bytes changed, such as a new NOAA revision, keeps its own retrieval time. This happens when a snapshot first enters a database. A database that already holds the snapshot keeps the time it stored, so a republish that should carry the first times starts from an empty database and can reuse the cached downloads.

The import log retains logical CSV record numbers. These are not physical line numbers, because narratives can span multiple lines. The full original CSV row is retained as JSON beside the normalized record.

## Fields and interpretation

| Normalized field | NOAA field | Interpretation |
| --- | --- | --- |
| source_record_id | EVENT_ID | A source event record, potentially one tornado segment |
| source_episode_id | EPISODE_ID | An episode groups events and does not identify one tornado |
| rating | TOR_F_SCALE | Original reported F or EF category, with unknown preserved |
| time.begin/end | Numeric date/time components and CZ_TIMEZONE | Reported local standard time. An explicit source offset produces UTC |
| spatial.begin_point/end_point | BEGIN_LAT/LON, END_LAT/LON | Longitude/latitude endpoint pairs, no interpolated path |
| dimensions.length_m | TOR_LENGTH | Miles converted to meters, scope remains tornado or segment |
| dimensions.width_m | TOR_WIDTH | Yards converted to meters, not visible funnel width |
| impacts | Separate direct/indirect casualty columns | Reported values, blanks remain unknown |
| nominal_usd | DAMAGE_PROPERTY, DAMAGE_CROPS | Parsed K/M/B suffixes, no inflation correction |
| continuation | TOR_OTHER_* | Source continuation hints, no automatic storm merge |
| narrative | EVENT_NARRATIVE | Source text, not an independently verified museum account |

The adapter deliberately leaves UTC unresolved when a source timezone lacks an explicit numeric offset. It preserves the local date/time and a quality note. Summer records marked CST-6 remain UTC minus six. The adapter does not silently apply civil daylight saving rules.

Bad coordinates, negative dimensions, unrecognized ratings, equal reported start/end times, and replacement characters already present in published narratives produce quality notes. Missing numbers remain null. Reported zero values remain zero.

## International extension

Adapters must retain original scale, value or interval, authority, language, classification certainty, source record IDs, and time/position uncertainty. F, EF, IF, JEF, and TORRO remain separate scales. Normalization must not manufacture equivalent measured wind speeds.

JMA's CSV has duplicate blank header cells and explicit codes for tornadoes, other gusts, and uncertain phenomena. Its format guide distinguishes -9999 (unset) and -8888 (unknown). Retain those meanings in the source record. Three cases of July 9, 2010 flag one shared count of two partly damaged homes. Reconcile shared counts before any national total.

The mainland China database of Zhang and colleagues is a fixed version 2 file, so `atlas/china.py` reads it directly after checking its MD5 and SHA-256, with no snapshot table. Positions are the authors' geocoded points for a place description and carry no datum. A date range stays an approximate range. Times stay UTC+8 as recorded and are never converted. The time notes, both location columns and both damage description columns come from the yearbook the dataset names, so they are read only to confirm the row shape and are never published.

The [local JMA adapter](jma-adapter.md) retains every ordered case in a separate case table. Only explicitly classified tornadoes enter ordinary tornado search. F/JEF intervals, original Japanese labels, reported uncertainty and the scope of shared counts remain available. It does not update the current static atlas export.

## Static atlas publication

The browser index selects a reported start point, falling back to an explicitly labeled end point only when the start is missing. Records without either point remain searchable. Neither case creates a track. Search matches source identifiers, locality, state, county and reviewed aliases. Episode narratives are excluded from the browser export because they can describe several storms. The local archive retains them.

Reviewed aliases in `research/record-aliases.json` add search names without replacing source titles or ratings. The initial Joplin aliases refer to two separately reviewed county segments. They are not a complete event grouping. F and EF categories are separate filter values. Shared map colors indicate only the numeric category.

Detail files use content hashes in their filenames. A rebuild writes the details before atomically replacing the index, so an already loaded page is never handed different records under an old filename. A loaded page reads only the index it loaded, which is the current one or the one before it. After the new index is written, the export keeps the detail files those two indexes name and removes the rest. The index on disk can be a local export that never published, so the export also keeps every file named by the index on `origin/main`, which is the one the site serves after the last fetch. It never removes a file that `web/archive/index.json` or an archived page names. A rebuild that writes the same index again starts no new generation and removes nothing, and so does a previous index it cannot read. A removed file stays in the history of the repository. A rebuild can also be run so that it keeps every detail file already on disk, as the rebuilds of December 15 and December 24, 2026 were. The files it keeps are named by no current index, nothing reads them, and the next rebuild that changes the index removes them unless it is run the same way. Source revision and SHA-256 travel with each public detail record. Natural Earth provides modern geographic context, not historical boundaries.

GitHub Pages publishes a site of at most 1 GB. `tools/check_catalogue.py` counts every file under `web/` and fails once the tree passes 900 MiB, which is 943,718,400 bytes.

## Separate exhibit layer

The first exhibit has a stable museum ID, a linked source record with a match rationale, preserved geometry and a footage observation register. The register distinguishes an inspected still from an attributed creator annotation. Video locators are checked against source duration and recorded inspection coverage. Historical times and camera positions remain null. The current schema rejects any registration value other than null until a future schema can require supporting evidence and uncertainty.

The separate replay package has an optional version 2 appearance timeline with
its own bounded source, continuous inspection, clock, camera with a fixed view,
rights and uncertainty requirements. It does not change the notebook's
unregistered observations or the published El Reno version 1 bundle. Its
normalized form keys are artistic parameters, not measured dimensions.
See the [replay package contract](event-replay-packages.md#optional-appearance-timeline).

Future registration needs a historical time basis, camera coordinates and direction, uncertainty, source locator and a confidence rationale. Media need creator, source URL and a reuse basis. Reconstruction parameters need an evidence reference or an explicit assumption label.

No present catalogue record claims to supply a finished reconstruction or a damage simulation.

## Survey photographs

`exhibits/el-reno-2013/damage.json` is the curated photograph manifest. It ties each original image URL and source photo number to a pinned SHA-256, byte length, dimensions, paraphrase of the source caption, reported local damage rating, descriptive location, credit and reuse basis. Snapshot hashes of the source page and use policy identify the archived evidence for those associations.

Exact camera coordinates and capture times remain null in this version. The validator rejects invented registration, unreviewed URLs and asset paths outside the selected gallery. It verifies each image checked into the repository against its pinned bytes. The restoration command can retrieve missing images but rejects changed downloads and existing corruption. It never treats a new remote image as automatically reviewed.

The 3D form study does not read catalogue ratings, path widths or photograph assessments as simulation parameters. Its geometric presets live separately in `web/vortex-model.mjs`. They are explicitly illustrative and supply no historical measurement.
