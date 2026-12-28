# Work ahead

The project can gain useful catalogue coverage before every tornado has a detailed reconstruction. The two should not be presented as the same level of completeness.

The destination is a museum where visitors can watch individual tornadoes unfold,
using documented paths and appearance evidence specific to each event when available.
Build the most infamous storms first, then expand toward the wider collection.
The [reconstruction plan](reconstruction-plan.md) defines the shared
playback approach, evidence levels and event selection process.

## Next exhibit work

The [NWRT source reader](../web/radar-source.html) now exposes the twelve retained
complete observations with selection, stepping and controlled display playback.
It preserves their irregular labels and the existing clock interpretation.
This is a documentary reading increment. The bounded historical appearance
reconstruction below remains unfinished.

1. Expand the initial El Reno register of seven clock samples into continuous shot coverage for both source videos, Dan Robinson's upload and the El Reno Survey's aligned edit of the same footage, including cuts, reuse credits and caption corrections. A [shot register of the Robinson upload](../research/robinson-shot-register-2026-11-16.md) now records its four passages, five transitions and a caption clock that changes its basis against the forward camera's own stamp. The exhibit's published register now carries those passages through its own reviewed El Reno dossier version. That version says `robinson-04` and `robinson-05` show the rear camera and that which caption basis matches the true time is open. The cut review found no reuse credit in the Robinson upload, though a credit shorter than four seconds could fall between its sampled frames. The Survey's edit, Vimeo `145291664`, was unavailable on 2026-11-16 and again on 2026-11-25, when a Vimeo oEmbed request for it answered 404, so its register is still missing. The El Reno replay now marks every NWS survey record in its scene, and a visitor can select one there.
2. Locate original footage and research that can establish camera position, direction and historical time. The full text of the Seimon El Reno Survey paper has now been read, though not its figure images. The [record of what it registers](../research/seimon-el-reno-survey-2026-11-11.md) lists the recordings it places in time or space and the inputs it cannot supply. Its strongest candidate, T. Marshall's view at 2314:42 UTC, is [not admitted](../research/marshall-qualification-2026-11-16.md), because the only known edit of that footage is not public, so no public route lets anyone inspect the interval.
3. Establish exact survey locations for the nine included NOAA/NWS photographs. Captions currently supply roads and landmarks only. A [decoded pixel comparison](../research/nws-photo-survey-joins-2026-11-11.md) now matches each photograph to one NWS Damage Assessment Toolkit survey record, and the gallery links each one to that record on the survey map. The surveyed point is the damaged structure. It is not a camera position or a capture time. Do not infer precise failure times or wind fields from a rating.
4. Build shared event playback around the existing El Reno timeline, then add one limited appearance reconstruction from registered observations. Identify the view and time range it represents. The shared playback is built as software, as its [acceptance record](shared-playback-acceptance.md) describes, and the published register still has one source. The appearance reconstruction is not built. Since a change merged on December 6, 2026, the El Reno replay draws an estimated funnel surface in the two periods for which Wakimoto and colleagues (2015) report a visible width, 23:24:38 to 23:24:50 and 23:24:54 to 23:25:06 UTC, as its [design note](el-reno-funnel-estimate.md) describes. The surface is labeled an estimate and is not this reconstruction. The bounded reconstruction of the exposure reported at 23:24:41 UTC still waits on a calibration record.
5. Deepen the existing historical exhibits and evidence dossiers. Joplin and Blackwell are already part of the collection, alongside El Reno, Tuscaloosa and Birmingham, Newcastle and Moore, Udall, and Greensburg. Confirm reconstruction order after usable path, timing and appearance coverage is reviewed. Historical testimony and later explanations need separate labels.
6. The geographic replay of Bridge Creek and Moore, May 3, 1999, the tornado the NWS labels A9, is done on survey anchors. [The replay](https://t92t1914.github.io/tornado-atlas/reconstruction.html?event=bridge-creek-moore-1999) places the 15 times that Speheger, Doswell and Stumpf (2002) print on a midline computed from the published damage outline, 13 as pins and two as stretches of the path. Every position is labeled an estimate, and movement between two pins is labeled interpolation. [A page](https://t92t1914.github.io/tornado-atlas/bridge-creek-moore.html) lists the printed times, the county segments and their sources, and the [design note](bridge-creek-moore-survey-anchors.md) gives the method and what the placement costs. Four chapters follow the county segments of Storm Data, each on the printed minute of a pin, and the package holds both counts of injured the sources print. The radar frames that note describes are not built.
7. The KTLX Level II track for A9 is done. KTLX is the NWS radar near Oklahoma City, and Level II is its archived base data. The track places the center of the circulation the radar shows on the lowest sweep of each archived volume where a stated method can place it, with the time of the sweep and the height of the beam. It stands beside the survey anchors as a radar track of the parent circulation and is not labeled a position of the tornado. A [design note](bridge-creek-moore-radar-track.md) gives the method and a trial of it on 20 volumes of the archive, in which 12 sweeps are placed, five are in doubt and three are not placed. Of the code, the repository holds the reader of the volumes, `atlas/level2.py`, and the placement of a sweep, `atlas/radar_couplet.py`, which is tested on sweeps written for the test. It also holds an extract of the 20 volumes, `exhibits/bridge-creek-moore-1999/ktlx-lowest-sweeps.json`, and `atlas/radar_track.py`, which runs the method on every sweep of it. A test computes the first table of the note from that extract with no volume present, and a [record](../research/bridge-creek-moore-radar-track-2026-12-26.md) lists every volume, pair and center the build computes. The package of the event carries the 12 placed points and one entry for every volume in replay manifest version 4, and both validators hold them to the gates they are placed from. The replay draws the 11 points whose sweeps lie inside its clock and lists all 12, and [the page of the event](https://t92t1914.github.io/tornado-atlas/bridge-creek-moore.html#radar-volumes) lists every volume with its result.

Replays, estimates and reconstructions are counted apart. Two storms have a
geographic replay, El Reno from published minute positions and Bridge Creek and
Moore from survey anchors. One replay, El Reno, draws an estimated funnel, in the
two periods item 4 names. No storm has an appearance reconstruction.

The [September 20 audience review](../research/audience-notes-2026-09-20.md)
supports prioritizing registered camera views, understandable map legends,
photographs linked to their sources and the human history. The first exhibit now brings
its photographs into the opening view. New exhibits need their own verified
photographs and rights records. A catalogue record alone does not supply them.

## Catalogue work

* US imports now cover every year from 1950 through 2025. Next, review historical naming and source anomalies while keeping records and events distinct.
* The local JMA adapter and separate source browser retain classifications, sentinel values, ordered source rows and F/JEF intervals. Review source revisions and remaining interpretation limits without merging ambiguous and other gust cases into confirmed tornado counts. The [JMA guide](jma-adapter.md#separate-source-record-browser) explains the existing browser export.
* Investigate international research datasets and reuse terms before adding further adapters. A [record of the terms](../research/international-reuse-terms-2026-11-21.md) of the European, northern Eurasian and mainland China datasets finds that only the China database is under an open license, CC BY 4.0. The publishers' terms for the other two say that publishing their records needs written permission.
* The mainland China database now has its own source browser at `web/china.html`, with geocoded positions, approximate date ranges and UTC+8 times labeled as such. Its place names, time notes and damage descriptions stay out, because a [record of the yearbook's reuse terms](../research/yearbook-reuse-terms-2026-11-22.md) found none on its publisher's pages or in web searches.
* Group county segments only with supporting identifiers or reviewed reasoning. A [record of NOAA's own continuation fields](../research/county-segment-links-2026-11-17.md) finds exactly one segment sharing an endpoint for 3,299 of the 3,737 records that name another county, from October 2006 on. Nothing is grouped yet, and a grouping still needs its own reviewed rule.

## Reconstruction work

The first procedural 3D form study now runs separately at `web/study.html`. It is an illustration with three adjustable forms, not an event reconstruction or fluid simulation.

* Represent observations, camera models, visibility and uncertainty independently of the renderer.
* Establish rights for any imagery from third parties that will be embedded or redistributed.
* Prototype wind and damage demonstrations as experiments with explicit assumptions. Do not label them reconstructions of an actual building failure unless supported.
* Include source comparison and uncertainty controls in the visitor experience.
* Make appearance, motion and supporting observations data specific to each event. Reuse the renderer and controls across exhibits.
* Publish bounded completed intervals and expand them as evidence improves. Do not claim complete event reconstruction from one reconstructed shot.

## GitHub and release work

The public repository is T92T1914/tornado-atlas. The workflow verifies the source bundle and tests before deploying the static web directory to GitHub Pages. Continue with evidence curation and small, reviewed releases.
