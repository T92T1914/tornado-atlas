# Bridge Creek and Moore 1999: survey time anchors in the replay

This note defines how a geographic replay of the tornado the NWS labels A9,
which crossed Bridge Creek, Moore and southeast Oklahoma City on May 3 and 4,
1999 UTC, carries the times its damage survey printed. It was written before
any of the code. The validators of the new coverage exist now, as [the package
guide](event-replay-packages.md#survey-time-anchors) describes, and so does
the build that places the printed times. The event has a row in the index, its
scene is built and its package is published, without the radar frames this
note describes. The note defines a new coverage for the replay contract, the
method that puts the printed times on the damage path, what that placement
costs where the path was wide, and why movement between the placed times is
labeled interpolation.

No source read so far gives a center line or timed positions for A9 as
coordinates. The NWS damage path is a filled polygon with one start time and
one end time. Speheger, Doswell and Stumpf (2002) print a start and an end in
their Table 1 and thirteen times at named places in their Table 2. Versions 1
and 2 of the replay contract require ordered minute positions from a
published center path, as [the package guide](event-replay-packages.md)
describes, so they cannot hold this storm without positions that nobody
published.

Two figures draw more than the tables say. Figure 10 of Speheger and
colleagues, on page 378, is an aerial photograph near Bridge Creek whose
caption says "Dashed line indicates convergent centerline of tornado path."
Figure 1 of Burgess, Magsig, Wurman, Dowell and Richardson (2002), on page
458, is a map of the damage track with the times of the KTLX radar signature
marked along it. The first version of this note knew both from their captions
alone. Both have since been read from the images in the two PDFs, with two
panels of Figure 8 of Speheger and colleagues, in
[the figure record](../research/bridge-creek-moore-figures-2026-12-23.md).
Positions of the center line, read from all six panels of Figure 8, are in
[the center line record](../research/bridge-creek-moore-center-line-2026-12-26.md).
Nothing read in either record moves a pin.

The replay shows three kinds of thing and labels each one. The damage polygon
is published. The position at a pinned time is an estimate placed by the
method below. Every position between two pins is interpolation. None of it is
a reconstruction, no anchor is an observed position, and nothing in the
package takes a funnel, a width or a wind from a rating.

Every length, width and position in this note comes from a run of the method
on December 23, 2026, made outside the repository from the files listed
below. The build repeats the run under test, and this note is brought up to
date if a number moves. The figure readings in the account of row 2 and in
cost 9 are the exception. They come from the figure record and the center line
record.

## Sources

| Source | Use here | Copy |
| --- | --- | --- |
| NWS Norman, [damage path KML](https://www.weather.gov/source/oun/wxevents/19990503/gis/19990503_overview_filled.kml) | The A9 polygon and its start and end labels | 153,447 bytes, SHA-256 `0382939d07a8cb1a34c2a484c8a5c86bb29cfd4f461ed0bbbb6297c3ee3053eb`, the same bytes on December 4 and December 23, 2026 |
| Speheger, Doswell and Stumpf (2002), Tables 1 and 2 and section 5 | The printed times and how they were made | As the [anchor record](../research/bridge-creek-moore-anchors-2026-12-15.md) gives it |
| Burgess and colleagues (2002), section 2 | The times that differ | As the anchor record gives it |
| Speheger and colleagues (2002), Figures 8 and 10, and Burgess and colleagues (2002), Figure 1 | Read after the method was set. They move no pin | As the [figure record](../research/bridge-creek-moore-figures-2026-12-23.md) and the [center line record](../research/bridge-creek-moore-center-line-2026-12-26.md) give it |
| Wurman, Alexander, Robinson and Richardson (2007) | One more time at Bridge Creek and a speed | As the [radar paper record](../research/bridge-creek-moore-radar-papers-2026-12-04.md) gives it |
| U.S. Census Bureau, TIGER/Line shapefiles, 2010 edition, under `https://www2.census.gov/geo/tiger/TIGER2010/` | The lines and points that Table 2 names | The seven files below, fetched on December 23, 2026 |

| Census file | Holds | Rows | SHA-256 |
| --- | --- | --- | --- |
| `COUNTY/2000/tl_2010_40_county00.zip` | Oklahoma counties as drawn for the 2000 Census | 3, 6, 10 | `0f04f4e08f24cf555a8a9a435d3847e804533f6c7c3e2cf1e5a2f141b65a4c36` |
| `PLACE/2000/tl_2010_40_place00.zip` | Oklahoma places as drawn for the 2000 Census | 1, 7, 9, 11 | `28d0f6e8c0347d61a509b3fbc8ff6d023ddcbf408479d4fe4cccb536f9829d31` |
| `PLACE/2010/tl_2010_40_place10.zip` | Oklahoma places as drawn for the 2010 Census | 2 | `ebb0f568f2537df4632b51196b1f883efb93fcb3d8d0fd7c5b8e9ef2c722c691` |
| `ROADS/tl_2010_40087_roads.zip` | McClain County roads | 4, 5 | `1c67ee2860e001c3596d0c2fd18b6194764dde418f76f8b804b339d113224d9d` |
| `ROADS/tl_2010_40027_roads.zip` | Cleveland County roads | 8, and the road of row 9 | `28a35614282d1102c6abab7f9323258b4cd1f8f88adb73dfcda30628df721fdd` |
| `ROADS/tl_2010_40109_roads.zip` | Oklahoma County roads | 13, and the road of row 11 | `3a6ac54fe0751560ff5988561f9cdd69e5f1694109b094ebc8342708940f675e` |
| `MIL/tl_2010_us_mil.zip` | Military installations | 12 | `f7d0c4da43145e667c00f7367dba7177c62307e51c6532894d86adc5ea86e5f6` |

Each road is looked up in the road file of one county. The same three road
files supplied the roads of the other readings discussed below. The Census
files are used to compute positions. The package carries the computed
positions and none of the Census geometry. The repository keeps an extract of
the features the placement reads. The
[reference line record](../research/bridge-creek-moore-reference-lines-2026-12-23.md)
gives the terms of the seven files and what the extract holds.

## What the sources give

The A9 placemark of the KML reads `ID: A9 F: 5 DATETIME: 3/2326 END_TIME:
4/0048 SOURCE: Detailed survey`. Its geometry is three polygons, each with an
outer ring and no inner ring. The main ring has 393 coordinate tuples and
encloses 49.3 square km. The other two rings have 4 tuples each. One encloses
2.2 square m and the other less than 0.001 square m. Both touch the main
ring from outside, and none of their vertices lies more than 1.2 m from it.
The replay takes the main ring as its outline. The two small rings are
recorded with their coordinates in the package's source notes and are not
drawn. The KML carries no center line and no time along the path.

Table 1 of Speheger and colleagues gives the start at 2326 UTC on May 3 and
the end at 0048 UTC on May 4. Table 2 gives thirteen rows for A9, each a named
place and a time printed to the minute. The anchor record quotes every row
and sets its digits against an image of the page.

Neither paper offers its times as independent of radar. Speheger and
colleagues write on page 373 that "The video and radar data enabled the
surveyors to determine the times at which the tornado crossed certain points
along its path." Burgess and colleagues write on page 457, of the times on
their own map of the path, that "Times along the path were calculated from
known damage times and radar positions of tornado signatures." On page 365
Speheger and colleagues "estimate that the times listed in Table 1 have a
margin of error of 1 min in most cases, and 3 min in the worst cases." They
state no margin for Table 2.

## The new coverage

Replay manifest version 3 admits one coverage, and versions 1 and 2 keep
theirs unchanged. Three of its four values are new.

```json
"coverage": {
  "positions": "survey_time_anchors",
  "between_positions": "outline_midline_constant_speed",
  "camera": "free_orbit",
  "appearance": "none"
}
```

`survey_time_anchors` means that the timed positions are estimates placed by
this method at times a survey printed, at irregular intervals, and that no
source published them as positions. `outline_midline_constant_speed` means
that between two neighboring timed positions the marker moves along a
midline of the published outline that the build computes, at one speed. `none`
means that the package registers no appearance. Both validators refuse a
version 3 package that carries an appearance timeline, a reported width or a
funnel estimate, and refuse any other combination of the four values. A
version 1 or version 2 package with the new values fails as it does today, so
the El Reno package and its tests do not change.

The clock keeps its five fields. For A9 it runs from `1999-05-03T23:26:00Z` to
`1999-05-04T00:48:00Z` with minute precision and the display zone
`America/Chicago`. A printed minute is taken as its first second. That is a
convention of this package and not a reading of the source.

The geometry of a version 3 bundle has three roles.

| Geometry | Role | Meaning |
| --- | --- | --- |
| One Polygon | `published_damage_outline` | The main ring of the NWS polygon, as published |
| One LineString | `derived_outline_midline` | The midline the build computes from that ring. It is not a surveyed center line |
| Two or more Points | `estimated_anchor_position` | A printed time placed on the midline. Each names its row |

`geography_source` stays the URL and SHA-256 of the KML, and every feature
repeats them as today. The manifest gains `placement_sources`, the URL and
SHA-256 of each Census file. The two tips come from the KML alone, and every
other pin names the Census files it was placed from. Each pin keeps the `utc`
and `display_time` of today's timed positions, on whole minutes, in order,
with the first and the last equal to the clock bounds.

Distance is carried in the package and never computed in the browser. The
midline holds `cumulative_m`, one distance in metres for each of its
vertices, and each pin holds `along_m`. At any second the distance of the
marker is linear in time between the two pins around it, and its position is
linear in longitude and latitude inside the midline segment that holds that
distance. Both validators check that the distances rise along the midline
and that every pin lies on the midline at its own distance.

A bundle member `anchor_rows` lists every row, pinned or not. Each row carries
the place and the time as printed, the normalized UTC minute, its locator in
the paper, its `placement`, the file and feature it was placed from with that
file's SHA-256, its distance along the midline in metres or the range of
distances of its stretch, and a `basis` of `estimate`. The same member lists
every leg between two neighboring pins, each with its length and a `basis` of
`interpolation`. A member `clock_notes` holds the notes described below, each
with every value and its locator. The validators refuse a row with any other
basis, a leg with any other basis, a row whose label, reference, placement
feature or display label calls its position observed, surveyed or measured,
a pin whose time or distance does not rise from the pin before it, a point
without a row and an unpinned row whose stretch does not hold the marker at
its printed time.

The replay validator reads the `timeline_media`, `footage` and optional
`cameras` members of every package, and version 3 keeps those rules. Three
validators of single members admit only the El Reno event.
`validate_footage` needs one to eight sources and at least one anchor. A9 has
no registered footage and no camera record, so its footage member lists none.
`validate_timeline_media` needs at least one frame, dated May 31, 2013 under
`assets/el-reno-2013/radar/`. The A9 clock spans two UTC dates, its frames
need their own source label and folder, and its member holds no frame until a
rights record allows one. `validate_history` holds the chapters and has each
one select a published minute of one hour, from 4 to 42, which is the El Reno
clock. The A9 clock crosses an hour, so a version 3 chapter names the UTC
minute of a pin, and the validators refuse a chapter at any other time.
`validate_history` also asks for one count of injured. The sources of A9 give
two, so its history member has to hold both. That member has a schema of its
own, and [the package guide](event-replay-packages.md#chapters-of-a-survey-replay)
describes it.

## The midline

The build computes the midline from the main ring alone.

1. The ring is projected to a local plane with its origin at 35.297 N, 97.654
   W, using the WGS84 radii of curvature at that latitude. One degree is
   90,957.093 m to the east and 110,946.023 m to the north.
2. The two ring vertices farthest apart are the tips. They are 57.36 km apart,
   at 35.12744 N, 97.89297 W and at 35.46670 N, 97.41704 W.
3. The tips split the ring into two sides. Each side is cut into 1,201 points
   at equal fractions of its length, and the first line joins the midpoints of
   the pairs.
4. The line is smoothed with a moving average over 25 points, cut short at the
   two ends of the line. At each point the direction of the smoothed line is
   taken from the points on either side of it, and the chord of the polygon at
   right angles to that direction is cut, 6 km to either side. The point moves
   to the middle of the chord. Where the cut meets the polygon in more than
   one piece, the piece nearest the point is the chord, and a point with no
   chord stays where it is. This is done three times.
5. The two ends are set back on the tips, the line is smoothed once more over
   9 points, and the ends are set on the tips again.

In this run the midline is 59.65 km long, which is 37.06 miles, and no part of
it lies outside the polygon. Speheger and colleagues print 37 miles in Table
1 and Burgess and colleagues 61 km on page 457.

The width of the polygon at a place on the midline is the chord at right
angles to the direction of the midline, taken over 150 m to either side.
Taken every 10 m, the chord is 1,449 m at its longest, 25.02 km along the
path beside the Grady and McClain county line, and its median is 641 m.
Inside the stretch of row 2 it reaches 1,448 m. Speheger and colleagues
describe the early path on page 373 as "nearly 1.5 km in diameter" at Bridge
Creek, and print a width of 1760 yards in Table 1, which is 1,609 m. The
polygon agrees with the first figure and is 160 m narrower than the second.
The comparison checks the method. The midline is still a computed line, and
no survey gave it.

## Where each printed time goes

A row pins the marker when the files give it a line that cuts the path or a
point. A row whose reference runs along the path, or covers a length of it,
is carried as a stretch.

1. `outline_tip`. The start and the end of Table 1 go to the two tips.
2. `line_crossing`. The row names a county line or a city limit that cuts the
   polygon from side to side. The piece of that line inside the polygon is
   taken, and the pin is the point of the midline nearest the middle of that
   piece. This is the midpoint of the damage polygon across the named line.
   Where the line cuts the polygon more than once, the row's own words choose
   the piece. The west limits of row 7 are the first piece the path meets, and
   for rows 9 and 11 the piece is the one the named road touches. A road named
   with a line chooses the piece and is not itself the line.
3. `edge_contact`. The row names an edge of an area, and the boundary of that
   area enters the polygon without reaching the midline. The pin is placed as
   for a crossing, from the middle of the piece of boundary inside the
   polygon.
4. `junction_point`. The row names two roads, and it is placed by this rule
   even when it also names a limit, as row 13 does. The two roads can meet at
   several points of the road file, and where they share a length every point
   of it counts. The reference is the meeting point nearest the midline, and
   the pin is the point of the midline nearest the reference.
5. `stretch`. The row names a community, or a corner that the files put at the
   reference of another row. It is not pinned. The row carries a stretch of
   the midline. For a community it is the part of the midline that the outer
   limit of its boundary encloses. For the corner it is the span along the
   midline of the piece of boundary inside the polygon. The build checks that
   the marker is inside the stretch at the first second of the printed minute.

| Row | Place as printed | UTC | Placement | Reference | Along the midline, km | Range, km | Polygon width, m |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Start | 2 mi SSW of Amber | 23:26 | `outline_tip` | Southwest tip of the ring | 0.00 | | |
| 1 | Southeast edge of Amber | 23:28 | `edge_contact` | Amber town boundary, 2000 | 3.31 | 3.11 to 3.52 | 1,102 |
| 2 | Bridge Creek | 23:47 | `stretch` | Outer limit of the Bridge Creek town, 2010 | not pinned | 14.98 to 24.72 | 1,124 to 1,448 |
| 3 | Tornado A9 moves into McClain County | 00:00 | `line_crossing` | Grady and McClain county line, 2000 | 24.73 | 24.39 to 25.03 | 1,431 |
| 4 | Newcastle (near Interstate 44 and State Highway 76) | 00:02 | `junction_point` | Where the two roads meet, 1,015 m from the midline | 26.13 | | 1,301 |
| 5 | Newcastle (near Interstate 44 and State Highway 37) | 00:09 | `junction_point` | Where the two roads meet, 1,511 m from the midline | 33.72 | | 412 |
| 6 | Oklahoma City (southwest city limits at Canadian River and Cleveland County line) | 00:12 | `line_crossing` | McClain and Cleveland county line, 2000, which is also the Oklahoma City limit | 34.89 | 34.81 to 34.90 | 402 |
| 7 | Moore (west city limits) | 00:22 | `line_crossing` | Moore city limit, 2000, first piece | 42.37 | 42.24 to 42.57 | 515 |
| 8 | Moore (Interstate 35 and Shields Blvd.) | 00:27 | `junction_point` | Where the two roads meet, 66 m from the midline | 44.98 | | 508 |
| 9 | Oklahoma City (city limits at Eastern Ave.) | 00:29 | `line_crossing` | The limit Moore and Oklahoma City share, 2000, second piece | 47.39 | 47.04 to 47.69 | 501 |
| 10 | Oklahoma City (SE 89th St. and Oklahoma County line) | 00:30 | `line_crossing` | Cleveland and Oklahoma county line, 2000, which runs along SE 89th St. | 48.50 | 48.23 to 48.75 | 516 |
| 11 | Del City (city limits at SE 44th St.) | 00:38 | `line_crossing` | Del City limit, 2000, first piece, which runs along SE 44th St. | 54.41 | 54.31 to 54.49 | 450 |
| 12 | Tinker AFB (northwest corner of base) | 00:40 | `stretch` | Tinker AFB boundary, 2010 | not pinned | 55.26 to 56.13 | 223 to 412 |
| 13 | Midwest City (city limits at SE 29th St. and Sooner Rd.) | 00:41 | `junction_point` | Where the two roads meet, 106 m from the midline | 56.09 | | 255 |
| End | Midwest City | 00:48 | `outline_tip` | Northeast tip of the ring | 59.65 | | |

The range gives the least and the greatest distance along the midline that
any point of the piece, or of the stretch, reaches. The width is the chord of
the polygon at the pin, and for a stretch the least and the greatest chord
inside it. In every `line_crossing` row the middle of the piece lies 1 to 9 m
from the midline. In row 1 it lies 363 m from it. The Start and End rows take
the first and the last place that Table 1 lists for A9.

The references of rows 6, 9 and 10 each name a second line that runs along
the first. It is the Oklahoma City limit in rows 6 and 9 and SE 89th Street
in row 10. The extract does not hold those two lines. On December 23, 2026
the piece of each of the three rows was compared with the full Census files,
and every vertex of it lay on the line its reference names.

Six rows rest on a reading that could be made differently. Each is given
here with the other reading and what that reading would change. No reading
was chosen for the speeds it gives.

Row 2 is not pinned. The place file of the 2000 Census holds no Bridge Creek.
The place file of the 2010 Census draws the town as a strip of 4.2 square km
along an outer limit and leaves out four areas inside that limit, 53.7 square
km together. The midline crosses the strip itself four times, for 0.11 km in
all. The stretch of row 2 is the part of the midline that the outer limit
encloses. It is 9.74 km long, more than thirteen minutes of travel at the
speed of the whole path, and nearly all of it lies in the areas the town
leaves out. The first version of this note called that span the part inside
the town boundary, which the file does not support. The other reading keeps
to the town as drawn. It leaves four spans of 15 to 46 m, and none of them
holds the marker at 23:47, so the row would carry no stretch. A pin anywhere
inside the stretch would state a position that Table 2 does not give. The
marker, moving from row 1 to row 3, enters the stretch at about 23:45 and is
16.03 km along the midline at 23:47, so the row holds without a pin. A pin at
the middle of the
stretch, 19.85 km, would put the marker 3.82 km farther along at 23:47 and
change its speed from 11.2 m per second to 14.5 before the pin and 6.3 after
it. Two panels of Figure 8 of Speheger and colleagues point a Bridge Creek
label at the path. The figure record puts the two points 17.65 and 17.98 km
along the midline, 1.62 and 1.95 km ahead of the marker at 23:47. A pin
there would be a placement from a figure read by eye. It is a third reading,
and it is not taken here.

Rows 4 and 5 use the word near, and both are placed at the point of the path
nearest the junction they name. Both junctions lie outside the polygon, 361 m
and 1,296 m from it. The other reading takes the road for the junction. The
polygon crosses State Highway 76 at 26.42 km, 0.29 km past the pin of row 4.
Interstate 44 lies inside the polygon twice. It runs inside it for 2.87 km,
between 27.17 and 29.81 km along the midline, and crosses it again at 32.18
km, 1.54 km before the pin of row 5. On page 373 Speheger and colleagues write
that the tornado "paralleled Interstate 44" and narrowed "as it struck an
overpass on the turnpike". The passage gives no time, so it does not choose
between the two readings of row 5.

Row 9 names a city limit and a road that crosses it. The limit is taken as the
line, as in rows 7 and 11. Eastern Ave. meets the limit at one point of the
piece, where a pin would be 47.22 km along the midline, 0.17 km before the pin
of row 9. The polygon crosses Eastern Ave. itself at 47.12 km.

Rows 12 and 13 name one point. In the files the northwest corner of the base
and the junction of SE 29th St. and Sooner Rd. are the same vertex, which is
also a vertex of the Midwest City limit of 2000. Row 13 names the junction and
keeps the pin. One point cannot hold two printed times, so row 12 is carried
as the stretch of the midline beside the piece of the base boundary inside the
polygon, which holds that corner. The marker, moving from row 11 to row 13, is
55.53 km along the midline at 00:40, inside the stretch. Pinned at the middle
of that boundary, row 12 would be at 55.79 km. For row 13 the other readings
are the crossing of SE 29th St. at 56.11 km and the middle of the piece of the
Midwest City limit inside the polygon, at 56.31 km, which is where a
`line_crossing` would put it.

## Movement between pins

Between two neighboring pins the marker moves along the midline at one
speed. A straight line between the pins was tried first and rejected. From
row 1 to row 3 it runs outside the damage polygon for 5.19 km and up to 823 m
from the midline. From row 4 to row 5 it is outside for 1.97 km, and from row
6 to row 7 for 4.76 km.

Table 2 gives no position between two printed times, and the package takes
none from another source. One speed along a computed line is an assumption of
this package. So at every second but the
first second of a pin's printed minute, the status beside the clock says
that the position is interpolated between the two pinned rows on either side
and names them. At the first second of a pin's printed minute it names the
row and says that the position is an estimate. It never says observed. While
the marker is inside a stretch, the status also names that row and its
printed time.

The speeds that follow from the pins are a result of the method and are not
shown as measurements.

| From | To | km | Minutes | m per second |
| --- | --- | --- | --- | --- |
| Start | 1 | 3.31 | 2 | 27.6 |
| 1 | 3 | 21.41 | 32 | 11.2 |
| 3 | 4 | 1.40 | 2 | 11.7 |
| 4 | 5 | 7.59 | 7 | 18.1 |
| 5 | 6 | 1.17 | 3 | 6.5 |
| 6 | 7 | 7.48 | 10 | 12.5 |
| 7 | 8 | 2.61 | 5 | 8.7 |
| 8 | 9 | 2.40 | 2 | 20.0 |
| 9 | 10 | 1.11 | 1 | 18.6 |
| 10 | 11 | 5.91 | 8 | 12.3 |
| 11 | 13 | 1.69 | 3 | 9.4 |
| 13 | End | 3.56 | 7 | 8.5 |
| Start | End | 59.65 | 82 | 12.1 |

The distances are rounded, so they add to 59.64 km.

## What the placement costs

1. Across the path. A pin sits in the middle of the damage polygon. The
   package uses no source for where inside the damage the center of the
   tornado was, so the pin can be wrong by up to half the width in its row. That is about 715
   m at row 3, 650 m at row 4, 550 m at row 1, 200 to 260 m from row 5 to row
   11 and 130 m at row 13. The polygon is the extent of damage. It is not the
   width of the funnel.
2. Along the path, at a line. A line that cuts the path at an angle is
   reached at different times on its two sides. The range in the table gives
   that spread, which is at most 0.65 km, at row 9. A pin can be off along
   the path by up to 0.35 km for that reason.
3. Along the path, at a junction. For rows 4 and 5 the junction is 1.0 and
   1.5 km from the midline, and the other reading of each row moves the pin
   by 0.29 and 1.54 km. At the speed of the whole path 1.5 km is about two
   minutes.
4. In time. Table 2 prints whole minutes and states no margin. Taking a
   printed minute as its first second can be wrong by a minute, which is
   about 0.7 km at the speed of the whole path. The times come partly from
   radar, so a radar frame shown at its own printed time is not an
   independent check on them.
5. In speed. The marker changes speed at every pin, from 6.5 to 27.6 m per
   second against 12.1 for the whole path. Over one or two printed minutes
   the rounding alone can double or halve a speed. Wurman and colleagues
   (2007) give 9.0 m per second for the tornado as it crossed Bridge Creek at
   2354 UTC. At that minute the marker moves at 11.2 m per second. The replay
   shows no speed, and
   its caption says why the marker changes pace.
6. In shape. The midline always moves forward. Speheger and colleagues
   report kinks in the path and, on page 377, a stretch north of the Canadian
   River where "for a short time, the tornado actually had a small westward
   component to its motion". The midline shows none of that.
7. In the outline. The main ring has one vertex for every 306 m of its edge
   on average. The two tips are the ends of the damage and are taken as the
   places of the Table 1 times.
8. In the reference lines. The county and city lines are those drawn for the
   2000 Census, the roads and the base those of the 2010 files, and Bridge
   Creek the outer limit of the town of the 2010 Census. None is a record of
   May 1999. The KML is in
   WGS84 and the Census files in NAD83, and this run treats the two as one
   frame. Lengths on the local plane differ from lengths on the ellipsoid by
   up to about 0.2 percent, which is why the package carries its own
   distances.
9. In the figures. Figure 10 of Speheger and colleagues draws a center line
   on a photograph near Bridge Creek. It prints no scale and no time, and it
   was not fitted to the ground. Figure 8 of the same paper draws that center
   line over a map of roads. The 107 positions read from its six panels lie
   between 159 m left and 202 m right of the midline, seen in the direction
   of travel. Where two panels show the same ground, their readings agree to
   within 60 m. Figure 1 of Burgess and colleagues marks
   fifteen times along the track. Laid on the midline, its marks lie as much
   as about 2 km from the marker, which is close to three minutes of travel
   at the speed of the whole path. The package uses none of the three.

## Notes beside the clock

The replay shows the disagreements of the sources beside its clock. Each
note gives every value with its locator and is never resolved in favor of
one.

| Quantity | Values | Shown |
| --- | --- | --- |
| Start | 23:26, Speheger and colleagues, Table 1, and the KML. 23:26:30, Burgess and colleagues, page 457, who then choose 2327. 1823 CDT, 23:23 UTC, the preliminary reports in the Storm Data tab of the NWS Norman event page, a beginning that Storm Data later changed to 1726 CST, 23:26 UTC | From the start to row 1 |
| Bridge Creek | 23:47, Speheger and colleagues, Table 2. About 23:50, Burgess and colleagues, page 457. 2354 UTC, Wurman and colleagues (2007), section "Radar observations of intense tornadoes", for the peak radar wind in a tornado "crossing Bridgecreek" | While the marker is inside the stretch of row 2 |
| End | 00:48, Speheger and colleagues, Table 1, and the KML. 00:47, Burgess and colleagues, page 457 | From row 13 to the end |
| Length | 37 miles, Speheger and colleagues, Table 1. 38 miles, the NWS Norman event page. 61 km, Burgess and colleagues, page 457 | Always |
| Injured | 583, the Tornado Data tab of the NWS Norman event page, which says that the number was estimated. 295, the preliminary reports in the Storm Data tab of the same page | Always |

The table writes each time with a colon. The notes carry the times as their
sources print them, such as 2326, 2326:30 and about 2350. The 1823 of the
event page stands under the heading Time (CDT), so its note adds the UTC
minute.

The marker is inside the stretch of row 2 at all three Bridge Creek times.
It is 18.04 km along the midline at 23:50 and 20.71 km at 23:54. At each of
the three it is in an area the town of 2010 leaves out.

Two more notes always show. The first says how the times were made. It
quotes Speheger and colleagues, page 373, for the survey times, and Burgess
and colleagues, page 457, for the times of their own map. The second quotes
the margin that Speheger and colleagues state for Table 1 on page 365 and
says that they state none for Table 2.

## What a visitor sees

The scene draws the published outline, the midline as a thin line whose legend
says that Atlas computed it and that it is not a surveyed center line, every
pin as a mark with its printed time and place, and the two stretches as marked
lengths of the midline. The marker has no funnel and no size. Chapters follow
the four county segments of the Storm Data publication, which begin at 1726,
1800, 1812 and 1830 CST, that is 23:26, 00:00, 00:12 and 00:30 UTC. They begin
on the pinned minutes of the start, row 3, row 6 and row 10. The KTLX frames
that the NWS page prints enter through the `timeline_media` member at their
own printed times, each with its credit, and only after its rights record
allows hosting. At 390 px the pins are listed under the scene, since the
labels of thirteen pins do not fit inside it.

## What stays out

The package holds no funnel, no visible width, no wind and no size taken from
a rating, and its validators refuse those members. The method of this note
reads no Level II radar data. The radar points the package also carries have
[a note of their own](bridge-creek-moore-radar-track.md), and none of them
moves a pin. The package closes none of the gates of the
[reconstruction plan](reconstruction-plan.md). Wurman (2002) describes the
Mulhall tornado of the same outbreak, as the
[intake record](../research/bridge-creek-moore-intake-2026-12-04.md)
explains, and is not a source for it.

## The build

`atlas/bridge_creek_moore.py` computes the bundle from these six files in
`exhibits/bridge-creek-moore-1999/` and fetches nothing. The radar points
come from files that [their own note](bridge-creek-moore-radar-track.md)
describes.

| File | Holds |
| --- | --- |
| `19990503_overview_filled.kml` | The NWS file as published |
| `reference-lines.json` | The extract of the seven Census files, with the address, size and SHA-256 of each |
| `anchors.json` | The parameters of the method, and each row as printed with its locator and its rule |
| `clock-notes.json` | The notes beside the clock |
| `history.json` | The four chapters by county segment and the two counts of injured |
| `replay.json` | The manifest seed, with the clock, the coverage and the digests of the eight source files |

`atlas/outline_midline.py` holds the plane geometry, and
`tests/test_outline_midline.py` checks it on shapes whose answers are known.
`atlas/shapefile.py` reads a Census file with the standard library, and
`tests/test_shapefile.py` checks it on archives written for the test. A rule
names how many pieces of its line the outline must hold, and the build stops
when it finds another number. The rule of row 2 names the five rings of the
town and the one run, and the rules of rows 9 and 11 must each find one piece
that the named road touches. Distances in the bundle are rounded to 0.001 m
and coordinates to 7 decimal places. Each pin is computed from the rounded
midline, so that it lies on the line the package carries.

`python -m atlas.bridge_creek_moore --census <directory>` cuts the extract
again from the seven files and prints the placed rows. It compares the KML
and each Census file with the SHA-256 the seed declares before it reads any
of them as a layer, and writes nothing when one differs. A test holds the
SHA-256 of the extract.

## What the build has to show

1. `python -m atlas.event_package --event bridge-creek-moore-1999 --output preview`
   and `python tools/check_exhibit.py` exit 0, and the El Reno package and
   its tests pass unchanged.
2. A test computes the midline, every pin and both stretches from the KML
   and the Census files by their SHA-256, with the steps and the numbers
   above, and compares them with the package.
3. At every second of the clock the marker is no more than 1 m outside the
   published outline, and it is inside each stretch at the first second of
   that row's printed minute.
4. Browser tests at 390 and 1280 px find the estimate label on every pin, the
   interpolation label at a second between two pins, every value of every
   note beside the clock, and no funnel.
5. A mutant that moves a pin by one minute fails, and so does one that
   labels the pins as observed.
6. Figure 10 of Speheger and colleagues and Figure 1 of Burgess and
   colleagues are read from their page images, and the anchor record says
   whether either one moves a pin.
7. Every radar frame the page hosts has a rights record that allows it.
8. The counts of the museum keep three things apart. This package adds one
   geographic replay. It adds no funnel estimate and no reconstruction.

Items 2, 3 and 5 hold for the bundle the build computes, in
`tests/test_bridge_creek_moore.py`. That test reads the retained KML by its
SHA-256 and the extract of the Census files. Where the seven files are
present it also checks the extract against them and their digests. Item 6
holds in [the figure record](../research/bridge-creek-moore-figures-2026-12-23.md),
which reads both figures from the images stored in the two PDFs, and
`tests/test_bridge_creek_moore_figures.py` computes its tables again.
Items 1, 4, 7 and 8 hold for the published package. The event has a row in
the index, and `tools/check_exhibit.py` compares the kept bundle and the kept
page with what the build writes.
`tests/browser/replay-survey-anchors.test.mjs` finds the labels and the notes
of item 4 at 390 and 1280 px. Item 7 holds because the package hosts no radar
frame. `tests/test_bridge_creek_moore_page.py` holds the counts of item 8, and
it shows that a row moved by one minute or a page that says observed makes
the kept files stale.

One part of "What a visitor sees" is not built. The replay shows none of the
KTLX frames of the NWS page. The scene writes the printed time and the label
of a row beside its mark where a wide scene has room, and a list under the
scene gives the place of every row at every width.
