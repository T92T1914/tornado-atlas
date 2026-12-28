# Geographic replay packages

`exhibits/events.json` is the reviewed event index. Each entry links to its
documentary and either a replay manifest or `null`. A documentary with
neither a replay nor a chronology opens a page that says there is no replay yet. It never borrows the default event's
geometry. An explicit unknown event produces an error. With no event parameter,
the index's default is used.

The first package is El Reno. Joplin still has only a documentary. This implements
a reusable selection and loading boundary, not a second historical replay or a
historical appearance reconstruction.

## Publication contract

`exhibits/el-reno-2013/replay.json` declares schema version 2, event identity,
the bundle path, UTC clock bounds, display time zone, minute precision, timing
basis, geographic source URL and SHA-256, and supported coverage. Version 1
supports published minute positions, linear longitude/latitude interpolation,
a freely orbiting camera, and an illustrative symbol. Other coverage values
fail validation. It requires one center path, one closed outline without holes,
ordered minute positions with source display labels, and the existing
contract for a single footage source. Raw source conversion still preserves
polygon holes, but this renderer rejects them instead of discarding them.

Clock bounds use `YYYY-MM-DDTHH:MM:00Z` or `YYYY-MM-DDTHH:MM:00+00:00`.
The publication validator and browser accept both UTC suffixes. Compact dates,
times separated by a space, omitted seconds and other offset spellings fail before
publication, even when Python can parse them. This keeps a successful build
from producing a replay that the browser rejects. Raw source time labels remain
separate from this normalized package boundary.

Normalized geographic positions and footage anchors also use the expanded date,
`T` separator, explicit seconds and either UTC suffix. Geographic observations
remain on whole minutes. Footage anchors retain their recorded whole seconds,
including values between geographic samples. Fractional anchor times are rejected
because this viewer selects printed clock readings at a resolution of one second.
Neither timestamp validation nor that display resolution establishes clock accuracy.

Run `python -m atlas.exhibit` to regenerate the El Reno source bundle and the
registered package metadata. The source converter remains specific to the
reviewed El Reno inputs. It writes
`web/events.json` and `web/events/el-reno-2013.json`, adding the SHA-256 of the
exact UTF-8 bundle bytes. JSON uses LF endings, including on Windows. The build's
optional destination may select another directory, but its basename must match
the curated bundle path (`data.json` for El Reno).

Run `python -m atlas.event_package` to validate and publish every package in
the existing event index from its reviewed configuration and current bundle.
This command does not fetch or reinterpret historical sources. Each replay
supplies its own event identity, public bundle path and exact UTF-8 bytes.
Publication rejects missing or foreign replay inputs, evidence from another event,
changed provenance and bundle paths that collide with another registered
bundle, manifest, chronology or the index. The packet is assembled and
validated before any output is written. Filesystem writes are individual
writes, not a transactional deployment. The browser's existing integrity
checks still reject a mixed publication.

`python -m atlas.event_package --event joplin-2011 --output preview` publishes
the reviewed Joplin chronology without an El Reno replay input.
Publication of documentary chronology reads only the selected chronology,
its archived sources and documentary page. It does not need another event's
replay configuration, bundle or documentary page. The shared index must
remain valid, including distinct manifest and chronology publication paths.

Repeat
`--event` to select more than one event. A selected publication omits the
event index so it cannot advertise missing assets in a new output directory.
An event with only a documentary and no registered chronology or replay produces
no package assets. Its documentary remains the visitor entry point.

`build_event_packages(root, bundles, event_ids=None)` is the admission boundary.
Its bundle mapping must contain exactly the selected replay identities, with
each value `(public_path, exact_bytes)`. `replay_inputs` reads those bytes from
the committed museum or accepts an explicit converter override. The existing
`publication_artifacts` call remains compatible with the El Reno converter.
That convenience call supplies the converter's new bytes and reads existing
bundles for other registered replays. A fresh build of several events supplies all
new bundle bytes explicitly to `build_event_packages`.
Unchanged JSON metadata in the destination keeps its existing bytes. New or
changed metadata uses indented JSON with LF endings. Replay bundle bytes are
never reformatted. Metadata comparison preserves JSON value types, so a boolean
version cannot be retained as an equivalent number. The shared publication
checker uses the same comparison before the El Reno checks specific to its sources.

The publication tests include an independently authored software fixture
with two positions, a different clock, source identity and bundle path alongside
El Reno. It is confined to tests. Its source roles exercise the contract and
do not represent observations of a historical tornado.

`python tools/check_exhibit.py` checks that generated manifests match source
configuration and current bundle bytes. Python validates the syntax of the time zone
identifier without requiring a separate time zone database on Windows. The browser
loader and its Node test use `Intl.DateTimeFormat` to reject unknown zones.

The loader fetches with cache revalidation, checks schema and supported coverage,
verifies bundle bytes, and checks event/source/clock joins before enabling the
scene. A mixed publication fails visibly rather than rendering mismatched
evidence. This digest is a consistency check, not a signature or independent
verification of the historical claims. HTTPS or a localhost preview is required
for the browser's SHA-256 API. See the
[Web Crypto digest API](https://developer.mozilla.org/en-US/docs/Web/API/SubtleCrypto/digest)
and [API for the display clock](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Intl/DateTimeFormat).

## Optional appearance timeline

Replay manifest version 2 admits an `appearance_timeline` in the exact
bundle that passes the integrity check. Version 1 still rejects that field, including
`null`, and keeps its illustrative map symbol. The initial El Reno source package
opted into version 2 for four separately inspected stills published by the creator.
Its appearance windows remain empty. No historical appearance interval has
been admitted. A built source package does not establish public deployment.

The authoritative sparse declaration is
`exhibits/el-reno-2013/appearance-timeline.json`. It retains the exact creator
publication and JPEG locators, acquired response digests, UTC labels reported
in captions, inspection coverage, qualitative viewpoint, unquantified timing error
and independently worded visible characteristics. The player provides original
external links and text. It does not copy or display the source photographs,
and no image reproduction or adaptation grant has been established.

The reported labels select 397, 419, 482 and 535 seconds on the existing clock.
Those offsets express label arithmetic, without independently calibrated
alignment to the NWS minute positions. Each photograph is available only at
its exact reported label. The 22, 63 and 53 second gaps supply no appearance
state, persistence or interpolation. Shape, extent and all numeric historical
camera fields remain null. The historical form renderer draws no particle
form for these observations. The freely orbiting geographic view and its
optional illustrative map symbol retain their existing authored roles.

The build loads the declaration before publication validation and output.
`check_exhibit.py` compares its full JSON representation with the bundled
declaration, separately from the manifest's exact bundle digest. Coverage
reports four discrete photo instants in one sequence and zero registered
intervals. The dossier appearance classification remains unregistered.

Version 2 uses the same geographic clock, player, URL history and source
selector. Its windows are bounded by UTC times in whole seconds inside the
replay, with explicit gaps. Windows cannot overlap within one source.
Separate source versions can cover the same time for comparison. An
illustrative window has its own lane without a source, an authored basis and no
historical registration. A visitor selects that lane explicitly. A missing
window or unmatched source draws no funnel form and displays an unknown
state.

A registered window requires an exact original source and edit identity,
the continuously inspected presentation interval, a stated absence of
discontinuities, at least one interior timing anchor, a fixed camera
position and view with calibration and uncertainties, a rights record and
an explicit limit statement. Its form keys use the existing normalized
cone, wedge and rope parameters. Each key must coincide with an inspected
timing anchor, which supplies a source video position. The key is labeled
as an appearance observation linked to its source. Between keys the view labels
the form as interpolated. Those labels describe the evidence basis of
the assigned form, not a measurement of physical funnel width, wind or
damage. Intervals with a moving camera need a later reviewed contract rather
than pretending a sparse camera track is fixed.

The Python publication validator and browser loader enforce the same
admission fields before the form renderer receives a timeline. The shared
WebGL renderer accepts a resolved form state from the geographic replay's
`PlaybackClock`. It does not advance historical time itself. It draws a
grid without funnel particles in unknown gaps. The existing form study
continues to use that renderer for authored examples. Synthetic fixtures
exercise continuous playback, gaps, reverse seeking, source switching,
history and rejected registration. They establish software behavior only.
Neither the retained [Robinson source decision](../research/robinson-registration-decision-2026-10-04.md)
nor the [Marshall decision](../research/marshall-qualification-2026-11-16.md)
qualifies a real registered window.

The public spatial replay also shows an appearance evidence card linked to
sources for its existing checked paused frames. It links the original source
at that moment and leaves other times unknown. The card works without
WebGL. The form panel appears only for an admitted version 2 timeline,
and the documentary/source routes remain available without JavaScript.

## Survey context in the player

The El Reno replay reuses the existing survey inspector from its checked bundle.
Opening the damage panel mounts it once. A URL with a survey or fatality target,
or survey filters, opens the panel directly. Other events do not borrow this
survey. Its source links, assessment explanations, geographic comparison and
photograph attribution use the same components as the documentary and focused
survey page.

A selected NWS feature projects its preserved coordinates into the geographic
scene as an outlined diamond. This is an untimed surveyed outcome. The moving
center marker retains its separate basis of minute positions and interpolation.
Selecting a fatality record clears the survey diamond, preserving the separately
sourced record rather than assigning it a damage survey identity.

Every NWS feature whose point projects into the scene is drawn there as a small
open diamond, and each fatality record as a filled diamond with its written
label beside it as page text. The fatality diamond is drawn after the small
marks and after the outline of a selected feature, so neither covers it. A mark shows no rating,
no time and no extent.

The label uses the record's own short name, death count and location label. It
stays inside the scene and leaves its own diamond uncovered. Of the places
beside the mark, and then up to 70 px above or below it, it takes one that is
off the funnel label, the width tag and the center text, leaves the reported
width circle clear where a place allows, and covers the fewest marks. The
caption under the scene says how many marks the label covers. With no free
place it stays above its mark. While the view is changing the label keeps its
place beside its mark for as long as that place is free, and it chooses again
when the view comes to rest.

A press that does not drag selects the mark the pointer went down on. That is
the nearest mark within 12 px, the fatality record on its diamond or on its
label, and the next survey record in turn where several share a place. A finger or a
pen may move 10 px and a mouse 4 px before the press counts as a drag. Period
and comma move a ring across the marks in view from left to right, Enter
selects the ringed mark and Escape puts the ring away. A selection made in the
scene opens the inspector, clears a filter that would hide the record, does not
scroll the page or move focus, and writes browser history as any other survey
selection does. A selected fatality record has a second outline around its
diamond and its own status line under the scene, which says so when the
diamond is outside the view. Photograph mode and the study modes draw no marks,
apart from the diamond and label of a fatality record selected in the
inspector. Other events have none.

Before a survey action writes browser history, the player captures its running
clock and pauses. The observation, filters, source choice and moment then share
one URL. Back, Forward and reload restore them together. Replay seeks refresh
the observation's share links without replacing its photograph controls. A
missing photograph leaves its original NWS record and attribution accessible.
The documentary route remains available if the inspector cannot start.

## Spatial replay navigation

The replay owns its historical time and address together. Choosing a checked
footage moment or recorded observer sample adds a history entry. Scrubbing,
pausing and reaching the end update the current entry without adding a trail of
animation frames. Back and Forward restore the selected time paused, updating
the scene, radar, observer status and footage panel through the same clock.
During playback the address retains the last saved selection until playback
pauses or ends. The visible share link continues to identify the displayed whole
second. Settings for the free orbit and the observer toggle are not stored in the URL.

Existing links with a known `footage` ID still select that reviewed moment,
including older links whose `t` value differs. New navigation removes that ID
when moving away. Numeric `t` values retain supported fractional seconds instead
of being rounded during reload. A source clock shown throughout one printed
second does not make every fractional time its exact anchor, so new addresses
include `footage` only at the anchor itself. This preserves navigation precision
without claiming greater historical clock accuracy or registering a new frame.

The original documentary's footage links keep their existing behavior. The
optional player remains unloaded until requested. Browser regressions use
isolated local pages with external requests blocked and cover both appearances
at desktop and narrow widths. They do not validate the external video host,
physical devices or the historical source registration.

## Reported widths in the scene

A package may carry `reported_widths`, a record of widths that a source states
for a period of the replay clock. El Reno has one,
`exhibits/el-reno-2013/reported-widths.json`, with the two visible funnel
widths of Wakimoto and colleagues. Its source check is in the
[dated record](../research/el-reno-reported-widths-2026-11-23.md).

The record names its own sources, each with a citation, its address, the
retained copy that was read and that copy's SHA-256. Each width has an
identity, a `source_id` that names one of those sources, whole metres marked as
approximate, a period in whole second UTC inside the replay clock, a
statement, its limits, a review date and a locator that must point to a place
inside the retained copy. Periods are ordered and do not touch. The statement
is what the visitor reads, so both validators refuse one that does not give
its own size as `about` that many metres or does not name its own period from
its first second to its last. `placement` has one accepted value,
`replay_center_position`. `placement_note` says in words where the circle is
put when that position is interpolated, and `placement_note_published` says it
for a clock that falls on a published position.

The source prints its periods to the second and so does the replay clock. The
player draws a width while the whole second of the clock is one of the
period's seconds, both ends included, and draws none at any other clock. The
mark is a dashed circle of that diameter on the ground of the path scene,
centered on the replay's center position for that clock. A short tag inside
the scene names it. A caption under the scene gives the statement, the limits
and the placement note, and then says that the circle shows the size at the
scale of the scene and is not a footprint, a damage width or a wind field.
It adds that the circle is outside the view when it is. The caption shows
while the timeline is paused or running in real time. At faster rates only
the tag shows, so the page under the scene does not move.
Photograph mode and the study modes keep only the center marker. A package
without the record draws nothing and needs no change.

## Funnel estimate in the scene

A package that carries `reported_widths` may also carry `funnel_estimate`, a
record of an estimated funnel surface for the clocks that have a reported
width. El Reno has one, `exhibits/el-reno-2013/funnel-estimate.json`. The
[design note](el-reno-funnel-estimate.md) gives the derivation, each
assumption and what it costs. The estimate is not a reconstruction of the
funnel's appearance and closes none of the gates of the
[reconstruction plan](reconstruction-plan.md).

The record has one accepted `kind`, `estimate`, one `surface`,
`condensation_isobar`, one `sized_by`, `reported_widths_at_ground`, and one
`placement`, `replay_center_position`. Its `profile` is a Burgers Rott vortex
with its greatest speed in tenths of a metre per second, the radius of that
speed in whole metres, a `source_id` that names one of the record's own
sources and a locator. `top_metres` is the height the drawing stops at. The
`tag`, `statement`, `assumption` and `limits` are what the visitor reads. Both
validators refuse a tag or a statement that does not say estimate and name
the source of the profile, a tag or an assumption without the word assumed,
a statement without the profile's speed and radius, limits without
the height of the top, and any of these texts that uses the word
reconstruction. They also refuse an estimate in a package without reported
widths, and a top at or above the fitted condensation level of any width.

The record holds no width and no period. For a clock inside a reported
period the player takes that period's width, fits the condensation level so
that the surface meets the ground at that width and draws the surface as level
rings from the ground ring to the top, in one ink at low opacity, with the top
ring outlined. A scene narrower than 600 px draws 13 rings of 24 points and a
wider one 25 rings of 48, on the same ground ring and with the same top. At
every other clock it draws nothing. While the estimate is drawn the fixed
funnel illustration is not, so two funnels never stand on one point. A tag
inside the scene and a caption under it follow the rules of the reported
width's tag and caption. The canvas names the caption among its descriptions,
so a screen reader hears it. A control beside the illustration's control
turns the estimate off, and it shows only for a package that has the record.
Photograph mode and the study modes draw no estimate.

## Survey time anchors

Replay manifest version 3 admits a storm whose sources print times at named
places and publish no timed positions. Its design is in the
[note on survey time anchors](bridge-creek-moore-survey-anchors.md), written
for the tornado the NWS labels A9. The package of that tornado, Bridge Creek
and Moore of May 3, 1999, was published as version 3. It is of version 4
since it carries radar points. Version 4 keeps the rules of this section and
adds those of [the next](#radar-points), with a fifth coverage value and a
fourth role.
`atlas/bridge_creek_moore.py` builds its bundle, and
`atlas/bridge_creek_moore_page.py` writes the bundle to
`web/events/bridge-creek-moore-1999-bundle.json` together with the page that
lists its rows. An authored fixture,
`tests/fixtures/survey-anchors-synthetic.json`, exercises both validators,
and nothing in it is a historical record. Versions 1 and 2 keep their fields
and their rules, so the El Reno package does not change.

A version 3 manifest carries the fields of version 2 and `placement_sources`,
the address and SHA-256 of each file a position was placed from, apart from
the geography source. It admits one coverage.

```json
"coverage": {
  "positions": "survey_time_anchors",
  "between_positions": "outline_midline_constant_speed",
  "camera": "free_orbit",
  "appearance": "none"
}
```

The geometry has three roles. One Polygon is the `published_damage_outline`.
One LineString is the `derived_outline_midline`, a line the build computes
from that outline. It carries `derivation`, a statement of how it was
computed, and `cumulative_m`, one distance in metres for each vertex, which
starts at zero and rises. Two or more Points are `estimated_anchor_position`.
Each names its `row`, gives a whole minute in `utc` with its `display_time`
label, and carries `along_m`, its distance along the midline, and a `basis`
of `estimate`. The first and the last stand at the two ends of the midline
and at the two bounds of the clock.

The bundle member `anchor_rows` lists every printed row in `rows`, pinned or
not, and every leg between two neighboring pins in `legs`. A row holds a
short label, the place and the time as printed, the normalized UTC minute, a
locator, its `placement`, a `reference` in the museum's words, the files and
features it was placed from, its distance or the range of its stretch, the
width of the outline there and a `basis` of `estimate`. `placement` is one of
`outline_tip`, `line_crossing`, `edge_contact`, `junction_point` and
`stretch`. A stretch has a range and no pin. A leg names the two pins it
joins, its length in metres and a `basis` of `interpolation`.

The member `clock_notes` holds what the sources say differently, or say about
their own times. A `source_conflict` gives at least two values that differ,
each with its locator, and has no field that prefers one. A
`source_statement` gives one or more quoted values with their locators. Each
note is shown always, between two pinned rows, or while the marker is inside
a named stretch.

Both validators refuse each of the following.

1. A pin or a row whose basis is not `estimate`, and a leg whose basis is not
   `interpolation`.
2. A row label, a row reference, the name of a feature a row was placed from
   or the display label of a pin that uses the word observed, surveyed or
   measured.
3. A pin that lies more than 0.000005 degrees from the point of the midline at
   its own distance, a pin whose time or distance does not rise from the pin
   before it, and a midline that does not run from the first pin to the last.
4. A point without a row, a pinned row without a point, and a stretch whose
   range does not hold the marker at the first second of its printed minute.
5. An outline tip placed from anything but the outline, any other row that
   names no placement source, and a file the manifest does not declare.
6. A leg that does not join two neighboring pins, or whose length differs
   from their distances by more than 0.01 m.
7. A bundle that holds `appearance_timeline`, `reported_widths` or
   `funnel_estimate`, even as null.
8. Any other combination of the four coverage values, and any field the
   schema does not name, such as a width on a pin or a rating on a row.

The two tolerances are software limits. Neither is a historical uncertainty.
The fixture lists 59 such changes with a phrase of the message each validator
gives, and 3 changes that stay inside a limit, which both validators still
admit. `tests/test_survey_anchors.py` and
`tests/survey-anchors-model.test.mjs` apply every one. These checks hold a
package to its own declarations. They do not show that a placement is right.

The three words are looked for as whole words in ASCII letters. The text of a
clock note is not read for them, because a note may report what a source
measured.

The shape of a feature is checked first, for every replay version and in both
validators. A feature needs a geometry of one of the three kinds, properties,
and coordinates that are pairs of longitude and latitude. In a version 1 or 2
package both validators then hold every feature to its role, its file and the
clock, and ask for two timed points or more, one path and one closed outline.

The replay version has to be written as a whole number. The build refuses
`4.0`, and the browser reads the text of the manifest for it, because a parsed
`4.0` is `4` there.

The distance and the position of the marker are computed the same way in
`atlas/survey_anchors.py` and in `web/survey-anchors-model.mjs`. The distance
along the midline is linear in time between the two pins around the clock,
which is one speed for each leg, and at the second of a pin it is that pin's
own distance. The position is linear in longitude and latitude inside the
midline segment that holds that distance. The distances are the ones the
package carries and are never worked out again from the coordinates, and a
test compares the two implementations at 87 clocks of the fixture. What the
marker says about itself is worked out in the browser module alone. For the
first second of a pin's printed minute the marker carries the basis of that
pin. At every other second it carries the basis of its leg, the two rows on
either side and any stretch that holds it.

The player opens a version 3 package in a scene of its own, in
`web/survey-anchors-view.mjs`. The scene of versions 1 and 2 draws published
minute positions and stays closed for such a package. The new scene draws the
published outline, the midline, each pin as a circle, each stretch as a
dashed length of the midline and one marker with no size. A pin is an open
circle, and the pins on either side of the marker are filled. It draws no funnel,
no width and no wind. Its legend says that Atlas computed the midline and
that it is not a surveyed center line.

Beside the clock the page writes what the marker is. During the first second
of a pin's printed minute it names that row with its place and its printed
time and says Estimate. At every other second it says Interpolation and names
the two rows on either side. While the marker is inside a stretch it also
names that row, its printed time and the feature the stretch is placed from. The two words come from one table in
`web/survey-anchors-scene-model.mjs`, and a basis the table does not hold
stops the scene. A note shows while its own rule holds, with every value and
its locator, and no value is marked as preferred. A sentence quoted from a
source stands in quotation marks, and a printed figure does not. No speed is
shown, and a caption says why the marker changes pace at a pin. The clock and
its status stand under the scene, so a longer status moves the notes and the
list and leaves the scene where it is.

A wide scene writes the printed time and the label of a row beside its mark
where there is room. Under the scene a list gives every printed row with its
place, its time, its placement and its locator, so a visitor at 390 px reads
there what a narrow scene has no room for. A view nobody has turned is fitted
to the whole outline again when the scene changes size.

`tests/browser/replay-survey-anchors.test.mjs` holds this at 390 and 1280 px
for the fixture and for the published package. It takes its expectations from
the package files and not from the page modules. One part of the design note
is not built. The published package holds no radar frame, because the member
for such frames admits only those of El Reno today.

## Radar points

Replay manifest version 4 is version 3 with radar points beside the pins. Its
design is in the [note on the radar track](bridge-creek-moore-radar-track.md).
A radar point is the middle of a velocity signature in one sweep of one
radar, at the height of the beam there. It is not a position of the tornado,
and the marker does not read it. The package of Bridge Creek and Moore is the
one published package of version 4.
`atlas/radar_track.py` computes its radar part from the kept extract of 20
KTLX volumes, and `atlas/bridge_creek_moore.py` puts that part into the
bundle after the pins and the notes. An authored fixture,
`tests/fixtures/radar-track-synthetic.json`, exercises both validators, and
nothing in it is a historical record or a radar reading.

A version 4 manifest carries the fields of version 3 and `radar_sources`.
That field gives the address of the archive, the name, object key, size and
SHA-256 of every volume read, and the object key, size and SHA-256 of the
file the position of the radar was read from. The coverage has a fifth value.

```json
"coverage": {
  "positions": "survey_time_anchors",
  "between_positions": "outline_midline_constant_speed",
  "camera": "free_orbit",
  "appearance": "none",
  "radar": "lowest_sweep_velocity_couplet"
}
```

The geometry has a fourth role.

| Geometry | Role | Meaning |
| --- | --- | --- |
| Zero or more Points | `radar_couplet_center` | The center of the pair of gates of one placed sweep, with a `basis` of `radar_signature` |

A radar point names its `volume` and gives `utc` to the second,
`height_above_antenna_m`, `beam_height_m`, `beam_width_m` and `range_m`. It
has no field for words. It has no `source_url` either, because it comes from
no file of the geography, and `radar_sources` names what it comes from. A
radar point may lie outside the clock. The first of the published package is
of 23:22:07 UTC, nearly four minutes before the first pin.

The member `radar_track` gives what the points are placed from.

| Field | Holds |
| --- | --- |
| `method` | The 13 numbers of the method |
| `radar` | The name and the position of the radar, two heights of its site, the file the position was read from with the values it stores, and what the position assumes |
| `archive` | The statement the terms of the archive ask for, the gaps of the archive and the files that are cut short |
| `entries` | One entry for every volume of `radar_sources`, in the same order |

An entry gives the `volume` with its size and SHA-256, the `sweep`, the
`pair` and a `result` of `placed`, `in_doubt` or `not_placed`. The sweep
gives its first and last time to the millisecond, the azimuth of its seam and
its Nyquist velocity. The pair gives its two gates, the distance between them
in meters and their velocity difference in meters per second. A gate gives
its azimuth, the elevation of its radial, its slant range, its time, its
stored velocity and its unfolded velocity. An entry above the floor of the
method adds a `center` and three `variants`. The center gives the place, the
time and the four lengths of a radar point. A variant gives its name, its
center, the distance of that center from the center of the method and its
velocity difference. A variant that finds no pair gives null for the three.

`validate_radar_track` in `atlas/survey_anchors.py` and `validateRadarTrack`
in `web/survey-anchors-model.mjs` hold the radar part to its own numbers.
Each works the result of a sweep out again. A pair below the floor is not
placed. A sweep above the floor is in doubt when a variant finds no pair,
lies below the floor or puts its center farther away than the doubt
distance. A placed entry whose variants put it in doubt is refused, and so is
an entry in doubt that no variant puts in doubt. The package gives a distance
in whole meters, and the checks compare that number with the limits of the
method. The build stops where rounding would carry a distance onto a limit.

Each validator also works the numbers of an entry out again and refuses a
member that disagrees with them. From the two gates it takes the distance
between them, the place halfway between them, both beam sizes and the height
of the beam center. From the place of the center it takes the range from the
radar and the distance of each variant. The build places a gate on the
ellipsoid and the checks place it on a sphere, and the two differ by 0.56
percent at most, at the equator. A distance may differ from the one worked
out again by 1 percent of it and 3 m. A center may lie 1 percent of its range
and 3 m from the place halfway between its gates. At the range of the first
published point that is about 600 m, so this check refuses a center far from
its gates and admits one a few hundred meters off. In the published package
the largest such distance is 139 m, 0.23 percent of the range. A beam size
or a height may differ by 1 m. These are software tolerances and no
uncertainty of a place. The time of a center is the time halfway between
its gates to the nearest second, and a half second goes up. An unfolded
velocity differs from the stored one by whole Nyquist intervals. A radar
point has to equal the center of a placed entry, every placed entry needs
its point, and no sweep has two. The words observed, surveyed and measured
are refused in every text of the member.

These checks read no radar data. They show that the member agrees with
itself, and they cannot show that the two gates are the ones the method
takes. `tests/test_radar_track_package.py` shows that. It computes every
entry again from the kept extract and compares it with the kept bundle.

The fixture lists 141 changes that both validators refuse and 11 that both
still admit. Six of each lie a little past and a little inside a tolerance. `tests/test_radar_points.py` and
`tests/survey-anchors-model.test.mjs` apply them. One more test puts a value
of another kind at every place of the radar sources, the coverage, the
member and the properties of a radar point, and holds the two validators to
the same verdict on each. Another does so at every place of every feature, and
also takes away each member of a feature, which makes 895 changes of the
version 1 fixture in `tests/fixtures/package-synthetic.json`, 1,707 of the
version 3 fixture and 2,155 of the version 4 fixture.

The loader reads the clock from the first and the last pin and passes over
the radar points. `prepareSurveyTrack` takes its pins by their role, so the
marker of a version 4 package stands where the marker of the same package
without its radar part stands. Tests hold that at every second for the
fixture and for the published package. A version 3 package validates as
before. It has no `radar_sources`, no fifth coverage value and no radar
role, and both validators refuse each of them in it.

`prepareSurveyTrack` also gives the radar points in the order of their
sweeps, each with its second on the clock and whether that second lies inside
the clock. `radarPointsAt` takes a second and gives the points the scene
draws there. A point is drawn from the second of its sweep to the end of the
clock, and a point outside the clock is never drawn. The scene draws each
point as an open gray diamond on the flat plane and not at its height, joins
no two of them and marks none as the current one. The legend takes the name
of the radar and the limit between the two gates from the package, and the
text on the archive takes its gaps and its short files from there. The list
ends with the statement on the archive that the package carries. A version 3
replay shows none of this.
`tests/browser/replay-radar-points.test.mjs` tests the scene, the list under
it and the list of volumes on the page of the event.

## Chapters of a survey replay

A package of version 3 or 4 may hold a member `history` with the chapters of
the path and the counts of injured. Its `schema` is 2. Schema 1 is the
history of El Reno, which `atlas/history.py` checks, and a survey package
that carries it is refused.

A chapter is one segment of the path as a source lists it. It gives the two
printed times and the two printed places of the segment, the killed and the
injured the source counts there, a locator and a UTC minute. That minute is
the printed minute of a pin. At any other time the marker stands between two
rows and its place is interpolated, so both validators refuse a chapter that
opens there or on the minute of a stretch. Chapters are in order of time and
no two open together. The member names its source once, with the address and
the SHA-256 of the file.

`injured` lists every count for the whole path that the sources print, each
with its locator and its address. No two are the same, and no field prefers
one. The member has no field for a length, a width, a rating or a wind of a
segment.

`exhibits/bridge-creek-moore-1999/history.json` holds the member of Bridge
Creek and Moore. Its four chapters are the county segments of Storm Data, and
they open on the start and on rows 3, 6 and 10. The two counts of injured are
583, which the event page of NWS Norman says was estimated, and 295, which
stands in a table of preliminary reports on the same page. Both also stand in
a note beside the clock, and the build stops when the two disagree. The killed
of the four segments add up to 36 and the injured to 583.

The player lists the chapters under the scene. Each names the segment, its two
printed times, its places, its counts and the row it opens on. A button on
each and two buttons above the list move the clock to an opening. The list
marks the chapter the clock is in, and the scene draws nothing for it. A
package with no such member shows no list. The page of Bridge Creek and Moore
lists the same four segments in a table after its printed times, with the sums
of their counts.

`tests/fixtures/survey-history-synthetic.json` holds an authored member with
42 refusals, and `tests/test_survey_history.py` and
`tests/survey-history.test.mjs` hold both validators to them. The second also
compares the two at every place of the member with 17 values of other kinds.
`tests/browser/replay-chapters.test.mjs` holds the list at 390 and 1280 px.

## Extending reviewed coverage

Adding an index row alone does not create a replay. A new event needs its own
reviewed source transforms, documentary, bundle and package. Media validators
specific to the event also need review. Clock bounds must agree with actual source
positions. Do not populate absent observations to satisfy the loader.

An event can hold a replay and no evidence dossier. Bridge Creek and Moore is
the first. Its documentary route is `bridge-creek-moore.html`, a page that
`atlas/bridge_creek_moore_page.py` writes from the bundle, so the page prints
no row and no note the package does not hold. `tools/check_exhibit.py`
compares the kept bundle and the kept page with what the build writes. The
coverage page states each layer a dossier would supply as not linked, except
the radar layer of a version 4 package. That layer has the state `context`
and a label that says what the radar points are. The
count of exhibits in the README figure counts source dossiers and leaves the
event out. The menu does not pass the event to the two laboratory pages,
which hold no account for it.

The synthetic fixture for a second event exercises identity selection and loading by
relabelling test data. It does not establish a separately sourced event or prove
that every future geography renders correctly. Historical camera registration,
appearance geometry, continuous footage synchronization and switching the player
between several sources remain outside version 1.

## Documentary chronologies

Event index version 2 adds a nullable `chronology` path. Version 1 remains
readable. A chronology is independent of geographic replay. Joplin now loads
seven reviewed NWS entries through the shared event selector and PlaybackClock,
while its geographic replay remains null. Tuscaloosa and Birmingham loads four
entries the same way: the NWS Birmingham survey's approximate start and end and
the December 2011 assessment's Table 1 interval, with their conflict left open.
Blackwell remains a documentary with unresolved clock labels, without a
chronology assigned to it.
Version 2 rejects assigning both modes to one event. A future combined view must
explicitly synchronize their evidence before enabling that combination.

`exhibits/joplin-2011/chronology.json` supplies chronology schema version 2.
Version 1 remains readable without radar context, and Tuscaloosa and Birmingham
uses it. Sources have preserved archive paths and SHA-256 values checked during
publication. A source is a retained PDF, or the archived text of an undated web
page kept under the event's exhibit folder. Entries carry their original clock
labels, normalized UTC minute, reported or approximate precision, account,
limits and source page. An entry citing archived page text has a null page, and
only PDF sources can carry the later assessment routes. Unknown times cannot be
inserted into a timed sequence. Coordinates, camera registration and appearance
fields are rejected by this schema.

The browser holds the latest earlier entry between observations and labels that
gap. It never interpolates documentary text or positions. Play, pause, rate,
entry selection, minute seeking and a shareable `t` URL use the existing clock.
Entry changes create history entries, while scrubbing replaces the current URL.
Back and forward restore the selected time paused. Hidden pages pause playback.
Pauses for visibility and reduced motion save the current minute in the existing
URL, so reload restores the selected documentary and radar label.
No media player or external source needs to load for the evidence text to work.
The documentary page remains a noninteractive alternative.

Controls and animation callbacks read the same monotonic wall clock. A queued
animation frame can carry an earlier timestamp than a speed change handled
during that display frame. The chronology reads the current clock when the
callback runs, so that schedule does not halt playback. Minute selection and
documentary precision remain unchanged.

The existing exhibit build publishes the chronology under `web/events/`.
`check_exhibit.py` compares it with the reviewed input. Python checks the archived
source hash. Browser validation checks schema, event joins, ordering and source
locators. Those checks preserve the curated contract, not independent historical
verification. The source is a retrospective assessment, not a synchronized feed
of what every observer knew at each moment.

## Printed radar context

Chronology version 2 adds one `radar_context` with an exact retained dossier
reference, a media identity, seven ordered printed UTC minute labels and a
navigation basis. The reference includes the full logical dossier digest,
exact digest of the file bytes and immutable path for the event. Publication checks
its association in the existing archive history, its actual bytes, the radar
record's independent statuses and labels, and the complete PNG's byte digest
and dimensions. The figure, source, creator credit, inspection, account and
reuse limits come from that dossier. They are not copied into another registry.

The reference names a retained revision and never the current one. The dossier
lists the chronology among its inputs with a digest, so a revision cannot be
named by the file its own digest rests on. When the rows the replay reads are
reworded, the reference moves to the revision that holds the new words. The
dossier then takes one more revision that changes no sentence and lists the new
digest of the chronology. `tests/test_joplin_chronology_reference.py` holds the
rows of the named revision to the rows of the current dossier, so the replay
and the dossier page give one account in one wording.

The browser loads this pin once through the shared bounded dossier loader, which
hashes before it parses. Malformed chronology metadata rejects the package. A separate
failure of the radar request, verification or record resolution shows unavailable
radar context with recovery through the documentary and the pinned revision, while retaining
the valid documentary clock. The radar request and body have an abort
deadline of ten seconds. Reload retries the request.

Joplin's 2224, 2229, 2234, 2239, 2243 and 2248 UTC labels select the existing
clock. Before 2224 it supplies no preceding radar observation. Between labels
it holds the latest earlier snapshot and shows elapsed navigation age from
the clock's seconds. That age is not radar latency or clock accuracy. Radar
context refreshes on every clock update, including 2239 and 2243 while the
documentary record remains at 2238. The 2253 panel stays in the whole figure,
outside the chronology's unchanged 2248 endpoint and outside seek choices.

The native picker, documentary controls, playback rate, pause, history and
shared `t` URL all use the same PlaybackClock. The existing photo viewer opens
the complete figure with source, credit, caption, failure and retry. Selection
identifies a printed pair in text. No panel crop, overlay, interpolated radar,
optical appearance, wind for individual buildings or camera alignment is introduced.
The existing documentary figure and caption remain readable without scripting.

The chronology passes the resolved derivative's `transformation.sha256` as
the optional `expectedSha256` selection in that same viewer. It reads at most
2 MiB and checks the complete response before decoding a Blob made from those
bytes. The existing figure is 1,222,331 bytes. One deadline of ten seconds covers
reading, hashing and explicit `img.decode()` completion. A monotonic expiry is
also checked after asynchronous completions, so delayed timer delivery cannot
authorize an overdue image. Failed checks retain the description, source,
direct file link and Retry. Closing, replacing or retrying the selection
aborts its request and retires its object URL. Late completions cannot display
an earlier selection. Callers without an expected digest keep ordinary image
loading. The preview and direct file link are outside this selected check.
Matching a retained fingerprint establishes file consistency, not publisher
authentication, historical timing, camera calibration or scientific accuracy.

The chronology pins the existing immutable radar dossier rather than its own
new current projection. The archive records the chronology input digest, so
a reference to that newly generated current dossier would create a circular
identity. Updating the chronology therefore requires a reviewed curated input
rebase with an explicit publication predecessor. Layer classifications remain
unchanged when their current dossier identity is refreshed. Build the archive
first, chronology/event packages next and coverage last, then check all three.

## Joplin assessment context beside a selected entry

The Joplin chronology now carries a version 3 reading declaration. Open
`reconstruction.html?event=joplin-2011&t=13140` to select warning 30 at the
reported 5:09 p.m. CDT minute. Its card links the later assessment's distinction
between that warning and the first siren. At `t=13260`, the reported
5:11 p.m. entry for the first siren also links the account of how some interviewees
interpreted the siren stopping.

The original selected account, limits, Table 1 citation on PDF page 8 and
qualification of the source clock remain above the later context. Each contextual
account keeps its complete retained limits, a link to the exact observation
in dossier revision
`09d52d18a513473b58530644e2b9741399978bc2a40f40a19499875cc95e2582`,
the original report passage and its static historical chapter section.
The distinction links PDF page 19 and `joplin.html#warning-context`. Cessation
links PDF page 11 and `joplin.html#siren-response`. Navigation through source
cards stays in the same retained dossier revision.

These are later assessment accounts, not new observations registered to the
moving clock. The warning explanation and selected interviews in Section 3
have a different scope from the limited Section 2 case study. Section 2 uses
54 residents' perspectives from 63 interviews, with nine excluded. That
denominator does not apply to Section 3. Individual reception and response
times, video alignment and coordinates remain null or unregistered. No
population rate, mortality explanation, survival counterfactual or current
siren guidance is supplied.

At `t=13440`, the existing rule of the latest earlier entry still selects the first siren.
This does not create a 5:14 p.m. event or assign a time when the siren ended.
Other chronology entry IDs receive no context. Previous entry, Next entry,
the time control, reload and browser history continue to use the same
`PlaybackClock` and selection path.

Version 3 preserves the seven original entries and radar declaration.
Its `reading_context` declares exact associations from entry to observation and
reuses the radar's retained dossier reference. The loader reads that file
once through the existing boundary, which is bounded and verifies bytes. It then
resolves the two optional panels separately. Unavailable or invalid reading context
leaves the documentary clock and valid radar usable. A failure of the radar
record's content check can likewise leave qualified reading available.
Missing reading context is admitted only in the loader's recovery path.
Default model and publication validation remain strict.

The browser checks file consistency and readable structure against the
declared reference. Publication validation supplies the checks of retained history and
logical digest. Neither establishes source authentication or expands
historical inspection or rights. Chronology and dossier interaction require
scripts. Without scripts, the existing historical chapter passages and source
links remain the documentary reading route. The metadata rebase retains the
previous current dossier and changes no historical accounts or classifications.

## Partial photographic forms

Appearance timeline version 3 extends the version 2 photographic sample with a
required nullable `partial_form`. Versions 1 and 2 retain their existing fields
and meanings. A replay manifest that carries one remains version 2. The same appearance input,
bundle build, hashed manifest, browser loader and PlaybackClock are used.

A form that is not null names an independently authored visible margin in a normalized
schematic plane, its component, two through 64 finite coordinate pairs, its
comparison basis, a separate construction/use basis and bounded limits. Closed
paths, collapsed segments, physical coordinates, duration fields and undeclared
fields are rejected. Source photographic `shape`, `extent` and all numeric
camera fields remain null. Schema validation checks the declaration's
consistency. It does not perform or authenticate its source review.

The original version 3 El Reno `wakimoto-visible-margin` sequence used the inspected 2015 PDF edition
for two reported labels, 23:25:01 and 23:25:09 UTC. Figure 10(a) enlarges the
Figure 9(a) exposure and supplies no additional exposure. The simpler of two
independently compared mathematical curves is the conservative default. It
expresses the visible southern margin's broad direction and bend. Fine
scallops, the opposite edge, upper/lower continuation, surface contact, depth,
physical dimensions and a numerical camera solution remain unestablished.

At that version 3 boundary, `t=1261` and `t=1269` used identical open margins
of 17 points and established no recovered change. The subsequent version 4 source
review replaces the 1261 margin with a separately compared partial body, as
described below. The 1269 margin retains its original points. The current
renderer uses an authored landscape display frame for filled forms. The
retained 1269 margin keeps its original isotropic plane. Neither supplies a
particle funnel, ground grid, historical camera projection or generic orbit
dependence. Its
mathematical points, framing and softness are display choices, not historical
measurements or error bounds.

At `t=1265`, every fractional neighbor and all other unsampled instants, the
form is null and the player clears the previous line. Seeking, playback,
source switching and browser history preserve that boundary. A photograph has
no duration, and timing uncertainty does not widen its appearance coverage. Source
text and original panel links remain usable when graphics fail. No source
photograph, raster, traced contour, annotation or figure layout is copied. AMS
copyright and the absence of a grant to republish the figure remain separate from
the independently authored factual schematic's construction/use record.

The version 3 margin declaration supplied six optical instants across two
sequences and two samples of partial form. Version 4 adds the separately supported
23:24:41 UTC condensation instant and now also supplies a partial body for the
existing 23:25:01 UTC observation. Its
registered continuous video interval count remains
zero, and the dossier's global appearance classification remains unregistered.
A qualified sparse photo interpretation and an inspected continuous video
window have different evidence requirements. No additional interior exposure
is universally required when every unsupported interior is explicitly unknown.

The source and qualitative comparison are recorded in
[El Reno review of partial margins](../research/el-reno-partial-margin-2026-10-11.md).

## Partial filled condensation at separate reported instants

Appearance timeline version 4 preserves the contracts for photographic samples and
open margins and adds `visible_condensation_region`. Replay manifests remain
version 2. A filled sample must state `closure: display_support_only` and
`completeness: partial`, with the existing independent authorship, normalized
schematic plane, component, comparison basis, construction/use basis and
bounded limits. Three through 64 distinct finite coordinate pairs describe
an authored display support. A boundary that intersects itself, contact between nonadjacent
segments, repeated vertices, adjacent doubleback, collapsed segments and
vanishing area are rejected by Python and the shared JavaScript geometry
validator. The numeric thresholds concern software/display precision. They
are not historical resolution or uncertainty.

El Reno adds `wakimoto-visible-condensation`, a single reported 23:24:41 UTC
sample at offset 1241, linked to Figure 5(a) on PDF page 10. Figure 13(a) on
page 23 is complementary context with the same label in whole seconds, without
claiming the identity of the original camera exposure or adding another observation.
The retained digest of the full PDF identifies an acquired edition, not an isolated
photograph or its original camera bytes.

Open `reconstruction.html?event=el-reno-2013&t=1241&appearance_view=photo&appearance_photo=wakimoto-visible-condensation`.
The existing renderer fills the broad partial condensation body in an authored
2.37:1 landscape display frame. The bright southern opening, subdued dark interior and
soft visible margin are qualitative display choices. Top and right edges are
view cutoffs rather than optical boundaries. Lower appearance is omitted
where the source does not resolve contact. Eight support vertices, color,
opacity, lower omission and softness are not measured contour, dimensions,
lighting, density or error bounds. Physical shape, extent and all seven numeric
historical camera fields remain null. No particle funnel, ground grid, moving
dust, geographic projection or generic orbit contribution is drawn.

Only the exact reported source label supplies this form. Fractional neighbors,
other sequences and every unsampled instant clear it. There is no hold, duration
or interpolated evolution. Selection, playback, history, reload and graphics
restoration follow the existing clock. The source record and original link
remain useful when graphics are unavailable.

The later 23:25:01 UTC sample, offset 1261, uses Figure 9(a), enlarged in
Figure 10(a) on PDF page 18. Its separately authored support of eight points
expresses the broad dark body, sloping southern boundary and brighter lower
left. The opposite margin remains unresolved, upper and right edges are view
cutoffs, and lower appearance is omitted. The reported 800 m and 500 m widths
refer to different definitions, and neither sizes this uncalibrated display.
The source record preserves their roles and the numeric camera fields remain
null. The [later source/output comparison](../research/el-reno-later-partial-body-2026-10-11.md)
records the specific inspection and construction basis.

The player provides separate links to the earlier and later partial views beside the
shared clock. Each selects its own reported time, sequence and source record.
Browser history, reload and shared moment links retain that selection. The
existing sequence menu changes the selected source while preserving time.
Selecting the other sequence at an unsupported time therefore shows unknown
appearance. Motion between the two stills is unknown, and the 23:25:09 UTC
margin remains separate from the two filled views.

Version 4 coverage reports seven optical instants in three sequences, three
partial forms comprising two filled condensation views and one open margin,
and zero registered continuous intervals. The dossier appearance classification
remains unregistered. The [specific source/output comparison](../research/el-reno-partial-condensation-2026-10-11.md)
records the permitted factual construction separately from copyright, qualitative
source correspondence, executed software checks and publication acceptance.
