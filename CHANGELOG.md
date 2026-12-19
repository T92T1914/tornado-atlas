# Changelog

Tornado Atlas numbers its versions by [semantic versioning](https://semver.org/). The public site publishes from `main` after every merge, so a version names a revision of `main` that passed every check and records what the museum held and did at that revision.

## 0.1.0, December 19, 2026

The first numbered version. It covers the work on `main` from the first commit of September 20, 2026 to this release. Counts are of source records, and one tornado can have several records.

### Catalogue

- United States: 80,318 records of the NOAA Storm Events Database from 1950 to 2025, 79,142 of them with a map position.
- Japan: 2,914 cases of the Japan Meteorological Agency from 1961 to 2026, 1,577 of them classified as tornadoes.
- China: 738 cases from 2003 to 2019 in version 2 of the database of Zhang and colleagues.
- Any catalogue record opens a source dossier without inventing an event history.

### Exhibits and dossiers

- Source dossiers on seven tornadoes from 1955 to 2013: El Reno 2013, Joplin 2011, Blackwell 1955, Tuscaloosa and Birmingham 2011, Newcastle and Moore 2013, Udall 1955 and Greensburg 2007. Each dossier is published in `web/archive` with a history of its versions.
- The El Reno exhibit holds a geographic timeline, the published NWS outline and center path, 45 photographs linked to damage survey locations, a comparison gallery of nine photographs, two credited storm photographs, a sourced remembrance section and a footage notebook.
- A directory of inspected sources searches titles, locators, revision records and inspection scope across the dossiers.
- The radar comparison checks the 12 retained NWRT frames of El Reno against their decoded source pixels.

### Replay and studies

- The El Reno spatial replay places the 39 published minute positions of the storm on a stage in three dimensions with a shared clock, available radar and optional recorded observer context. Its funnel is an illustration drawn at one fixed size and labeled as not a reconstruction.
- For 23:24:38 to 23:24:50 and 23:24:54 to 23:25:06 UTC the replay draws the visible widths Wakimoto and colleagues (2015) report, about 500 m and then about 800 m, and an estimated funnel surface computed from the vortex Bluestein and colleagues (2018) fitted to radar data. The surface is labeled an estimate.
- The form study and the wind laboratory are synthetic. They draw an authored storm and an idealized rotating field and make no claim about a historical storm.

### Limits of this version

- No appearance reconstruction is published. The bounded El Reno reconstruction of the exposure reported at 23:24:41 UTC still waits on a calibration record.
- El Reno is the only storm the replay places on its path. Tuscaloosa and Birmingham opens in the replay page as a documentary chronology.
- Bridge Creek and Moore, May 3, 1999, has an [intake record](research/bridge-creek-moore-intake-2026-12-04.md) and a [record of its timed survey crossings](research/bridge-creek-moore-anchors-2026-12-15.md), and no page.
