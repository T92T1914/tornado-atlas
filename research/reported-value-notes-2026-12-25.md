# Notes after reported values: the sort of December 25, 2026

A dossier row gives the time and the place its source reports, most often in a
field named `reported`. No wording recast may change such a value. In 24 of these
values, across five dossiers, the string held a semicolon. In 22 of them the
words after the value were a note of the museum's own, most often about what it
had or had not established. This record sorts each of the 24 strings against the
source its row cites. The dossier versions of December 25, 2026 moved each note
into the `basis` note beside its value, and every value kept the bytes it had up
to the note.

Only strings that held a semicolon were sorted. Other reported values of the same
dossiers still end in a sentence of the museum's own. They are counted under What
the sort found and did not change. [A record of December 26, 2026](reported-value-notes-2026-12-26.md)
sorts them.

The Tuscaloosa dossier holds six more such values. They were sorted with the
first wording recast of that dossier, in a version of its own, and stand under
Tuscaloosa below. They are not among the 24. The El Reno dossier holds none.

## The rule of the sort

A clause stays in the value when it restates something the source gives, such as
a date, a phase of an account or a place. A clause moves when it is the museum's
remark on the value or on the item and not the time or the place itself. Most
such remarks say what the museum did or did not establish, such as a placement,
an alignment or a registration. The value ends where the note begins, which is not always the first
semicolon. A value that lists several dates from one source keeps the semicolons
between them.

A value is cut and never rewritten. Qualifiers the museum wrote inside a value,
such as "with inferred year 2012", stay where they are. They are listed under
What the sort found.

`tests/test_reported_note_moves.py` holds every value and every basis note quoted
here to the dossier version that made the move. `tests/test_tuscaloosa_recast_edge.py`
does the same for the Tuscaloosa section.

## How the sources were read

Thirteen addresses were requested on December 25, 2026 at 07:29 UTC. Twelve
answered with HTTP 200, and the table at the end gives the size and the SHA-256
of each response. The files were read as text and are not kept in the repository.

The thirteenth was the full text of the Barbe article at Europe PMC, which
answered with HTTP 500. Three other routes to the article returned a metadata
record, an error page and HTTP 400. Its page at PubMed Central was then read on
the same day without a retained copy. No digest is recorded for the article, and
the four quotations below were not compared with a file.

The two Greensburg records were read from the catalogue the repository retains,
`ncei:35934` and `ncei:35937`.

## Joplin

### `nist-rain-obscured-visual-confirmation`: publication time

Dossier `joplin-2011`, observation `nist-rain-obscured-visual-confirmation`, field `time/publication`.

Source: <https://www.nist.gov/feature-stories/joplin-tornado-calamity-and-boon-resilience-10-years>, the editor's note.

The source gives

> Editor’s note: This story, originally published on May 21, 2021, was updated on Dec. 9, 2021, to reflect the publication of the 2022 edition of the building standard ASCE 7.

The value, kept whole

> May 21, 2021, article publication; December 9, 2021 update

Both parts are dates the editor's note gives. Nothing moves, and the semicolon
stays.

### `usace-joplin-debris-quality-assurance` and `usace-joplin-debris-coordination`: event time

Dossier `joplin-2011`, observation `usace-joplin-debris-quality-assurance`, field `time/event`.

Dossier `joplin-2011`, media item `usace-joplin-debris-coordination`, field `time/event`.

Source: <https://www.dvidshub.net/image/423630/removing-joplin-tornado-debris-july-4>, the caption and the Date Taken field of photo 423630.

The source gives

> share notes on the debris removal mission the Corps has been tasked with by FEMA after a EF-5 tornado tore through Joplin, Mo., May 22.

The string before

> May 22, 2011 tornado, associated by the source caption; this photograph describes later recovery.

The value now

> May 22, 2011 tornado, associated by the source caption

The basis note now

> This photograph describes later recovery.

The caption names the tornado and its day and prints no year. The item gives
07.04.2011 as its Date Taken. The clause after the semicolon describes the
photograph and not the time of the event, so it is a note. Neither clock held a
basis note before.

### `barbe-joplin-temporary-care-phases`: event time

Dossier `joplin-2011`, observation `barbe-joplin-temporary-care-phases`, field `time/event`.

Source: <https://pmc.ncbi.nlm.nih.gov/articles/PMC6179717/>, Missouri Medicine 109(3), pages 172 to 174.

The source gives, as read without a retained copy

> By the morning of May 29, 2011, less than one full week after the tornado hit,

> By mid-August, the emergency department of the component facility was ready for use.

> In early October, the 34,000 square-foot component hospital was fully operational

> The Walden modular Mercy Hospital Joplin opened on April 15, less than one year after that fateful day in May 2011.

The string before

> May 29, 2011 setup bound; mid-August and early October with contextual year 2011; April 15 with inferred year 2012. Separate reported phases, no UTC alignment.

The value now

> May 29, 2011 setup bound; mid-August and early October with contextual year 2011; April 15 with inferred year 2012.

The basis note now

> The dates belong to separate reported phases, with no UTC alignment.

The three parts of the value are the four dates quoted above, so both semicolons
stay. The last sentence said how the museum treats those dates. The
clock held no basis note before.

### `mercy-joplin-temporary-care-phases`: event time

Dossier `joplin-2011`, observation `mercy-joplin-temporary-care-phases`, field `time/event`.

Source: <https://www.mercy.net/newsroom/mercy-hospital-joplin-quick-facts/>, the entries under Just the Facts.

The source gives

> May 28, 2011: Mercy opens 60-bed temporary tent hospital to serve the needs of Joplin

> August 2011: Modular hospital opens, replacing field hospital

> 2012: Mercy opens pre-cast concrete hospital with full-scale emergency department and birthing facilities that is 30 percent stronger than former hospital

The string before

> May 28, 2011; August 2011 with month precision; 2012 with year precision. Provider-reported opening descriptions, no UTC alignment.

The value now

> May 28, 2011; August 2011 with month precision; 2012 with year precision.

The basis note now

> The dates come from opening descriptions reported by the provider, with no UTC alignment.

The three parts of the value are the three dates quoted above, so both
semicolons stay. The last sentence said where the dates come from and that they are not
aligned. The clock held no basis note before.

### `nasa-joplin-aster-may30`: place

Dossier `joplin-2011`, media item `nasa-joplin-aster-may30`, field `place`.

Source: <https://science.nasa.gov/earth/earth-observatory/tornado-in-joplin-missouri-50755/>, the article text.

The source gives

> Over Joplin, Missouri, the supercell spawned an EF-5 tornado with winds higher than 200 miles (300 kilometers) per hour.

> The tornado track is light brown.

The string before

> Source-associated with Joplin, Missouri. Satellite raster is unregistered in Atlas; no coordinates or camera viewpoint assigned.

The value now

> Source-associated with Joplin, Missouri.

The basis note now

> Primary source association only. No registration or measurement from visual resemblance. The satellite raster is unregistered in Atlas, and no coordinates or camera viewpoint are assigned.

The article places the image over Joplin, Missouri. The second sentence said what
the museum had not done with the image. The Joplin page repeats the note beside
the image and takes the same words.

## Blackwell

### `blackwell-tonkawa-barograph`: place

Dossier `blackwell-1955`, observation `blackwell-tonkawa-barograph`, field `place`.

Source: <https://www.weather.gov/ict/udall_stormreport>, the section headed TONKAWA OKLAHOMA.

The source gives

> Mrs. Robert C. Walker reported seeing the funnel of a tornado located about one mile east of Tonkawa. Mrs. Walker had a micro-barograph in operation at the time.

The string before

> Barograph at Tonkawa; a funnel was reported about one mile east of town. The instrument site is not placed at that funnel location.

The value now

> Barograph at Tonkawa; a funnel was reported about one mile east of town.

The basis note now

> Attributed report wording only. No station, funnel, camera or building coordinate is registered. The instrument site is not placed at the reported funnel location.

Both halves of the first sentence restate the report, so the semicolon stays. The
second sentence said where the museum does not place the instrument.

## Greensburg

### The place of 14 observations

Dossier `greensburg-2007`, observations `two-county-records`, `comanche-beginning`, `kiowa-town-impact`, `ending-loop`, `county-clocks`, `boundary-coordinate-conflict`, `reported-dimensions`, `warning-sequence`, `tornado-emergency-example`, `event-casualties`, `city-count-scope`, `epa-response`, `dated-recovery`, `recovery-views`, field `place`.

Sources: the seven listed in the table below.

The sources give

> This was the beginning of the Greensburg tornado that eventually grew into a monster killer in Kiowa county (moving into Kiowa county at 2003 CST).

> This killer tornado started in Comanche county and crossed into Kiowa county at 2003 CST / 2103 CDT.

> The tornado began in Comanche county at 900 PM and ended at 1005 PM near Greensburg

The string before

> Comanche and Kiowa Counties, Kansas; places retained as described by the source.

The value now

> Comanche and Kiowa Counties, Kansas

The basis note now

> Attributed source text and separate retained record endpoints. No new surveyed point, camera position or continuous track. Places are retained as described by the source.

The first quotation is from record `ncei:35934`, filed under Comanche County, the
second from record `ncei:35937`, filed under Kiowa County, and the third from the
fact table on PDF page 4 of the 2008 report. The clause after the semicolon said
how the museum keeps places, so it is a note.

All 14 rows hold the same value. The sources of nine of them name both counties.
The sources of the other five do not.

| Source | Rows | Counties the source names |
| --- | --- | --- |
| `ncei-2007-retained`, records 35934 and 35937 | `two-county-records`, `comanche-beginning`, `kiowa-town-impact`, `ending-loop`, `county-clocks`, `boundary-coordinate-conflict`, `event-casualties` | Both, in each record |
| `nws-ddc-2008`, <https://www.weather.gov/media/ddc/Greensburg_1year_later.pdf> | `reported-dimensions`, `dated-recovery` | Both |
| `nws-ddc-2017`, <https://www.weather.gov/media/ddc/2017%20Spring%20Final.pdf>, the article on printed pages 6 to 8 | `warning-sequence` | Kiowa only, on printed page 6. Other articles of the newsletter name Comanche County. |
| `nws-warning-example-2010`, <https://www.weather.gov/media/directives/010_pdfs_archived/pd01005011a.pdf> | `tornado-emergency-example` | Kiowa only |
| `city-greensburg-2007`, <https://www.greensburgks.org/1258/2007-EF5-Tornado> | `city-count-scope` | Neither |
| `epa-greensburg-response`, <https://response.epa.gov/site/site_profile.aspx?site_id=2948> | `epa-response` | Kiowa only |
| `nws-ddc-recovery-gallery`, <https://www.weather.gov/ddc/greensburgfiveyear> | `recovery-views` | Neither |

### The place of two photographs

Dossier `greensburg-2007`, media items `nws-ddc-main-street-2008`, `nws-ddc-main-street-2012`, field `place`.

These two values held no semicolon and are not among the 24. Their basis note
did, and the same version rewrites it, so that no basis note of the dossier holds
one.

The basis note before

> Caption wording only; no recovered camera location or bearing.

The basis note now

> Caption wording only, with no recovered camera location or bearing.

## Moore

### `moore-response-weather-support`: event time

Dossier `moore-2013`, observation `moore-response-weather-support`, field `time/event`.

Source: <https://www.weather.gov/oun/events-20130520>, the Decision Support paragraph.

The source gives

> The following day (Tuesday May 21st), the NWS office provided a forecaster on site at the Moore IC, which was then moved to the Fire Station on SW 19th. The Moore IC was staffed with a NWS meteorologist from Tuesday - Saturday, providing on site weather support to the Incident Commanders and First Responders.

The value, kept whole

> After the May 20, 2013 tornado; on-site support from the following Tuesday through Saturday.

Both parts restate the paragraph. Nothing moves, and the semicolon stays.

### `moore-response-weather-support`: place

Dossier `moore-2013`, observation `moore-response-weather-support`, field `place`.

Source: the same paragraph.

The string before

> Moore incident-command locations as described by NWS; no surveyed station or camera point.

The value now

> Moore incident-command locations as described by NWS

The basis note now

> Attributed source wording, with no surveyed point or camera registration. No surveyed station or camera point is recorded.

The paragraph names the command post and the fire station it moved to. The clause
after the semicolon said what the museum has not surveyed.

## Udall

### `udall-directional-damage-comparison`: place

Dossier `udall-1955`, observation `udall-directional-damage-comparison`, field `place`.

Source: <https://www.weather.gov/ict/udall_stormreport>, the section headed UDALL, KANSAS.

The source gives

> Udall, Kansas, about 30 miles southeast of Wichita, underwent almost complete destruction from the tornado which struck about 2235 CST.

The string before

> Udall, Kansas; individual objects remain unlocated in Atlas.

The value now

> Udall, Kansas

The basis note now

> Attributed source wording, with no surveyed point or camera registration. Individual objects remain unlocated in Atlas.

The section names the town. The clause after the semicolon said what the museum
has not located.

## Tuscaloosa

Six reported places of the Tuscaloosa dossier held a semicolon. Five lost a note
of the museum and one stays whole. The move was made by the version that first
recast the wording of that dossier, so four of the five basis notes below also
show a recast of the words that stood there before.

Two addresses were requested on December 25, 2026 at 08:08 UTC and a third at
08:45 UTC. The second table under Responses gives each answer.

### `usgs-tuscaloosa-landsat-scar`: place

Dossier `tuscaloosa-birmingham-2011`, media item `usgs-tuscaloosa-landsat-scar`, field `place`.

Source: <https://www.usgs.gov/media/images/tuscaloosa-birmingham-tornado-scar-april-2011>, the detailed description. The address answered HTTP 403, so the page was read in the Internet Archive capture of December 17, 2025.

The source gives

> The roughly west-east trail of destruction from the April 27, 2011, Tuscaloosa-Birmingham tornado is clearly visible in these Landsat images.

The string before

> Source-associated with the Tuscaloosa-Birmingham damage corridor. Raster is unregistered in Atlas; no coordinate or camera viewpoint assigned.

The value now

> Source-associated with the Tuscaloosa-Birmingham damage corridor.

The basis note now

> Primary source association only. No registration or measurement from visual resemblance. The raster is unregistered in Atlas, and no coordinate or camera viewpoint is assigned.

The page ties the image to the trail of destruction of that tornado and gives no
coordinate. The second sentence said what the museum had not done with the image.

### `rosolowski-2022-reported-viewpoint`: place

Dossier `tuscaloosa-birmingham-2011`, observation `rosolowski-2022-reported-viewpoint`, field `place`.

Source: <https://twister.caps.ou.edu/papers/Oliveira_Xue_RobertsBAMS2022.pdf>, Table 2 on PDF page 10 and the sentence that introduces it on PDF page 9.

The source gives, in the row of J. Rosolowski, the location

> 33.19472°N, 87.52420°W

and, in the column headed "Approx. distance to tornado (m)",

> 150–200

Its text says the table shows

> their distances to the tornado's center line (determined from Fig. 5)

and Figure 5 is the map of the early damage path.

The value, kept whole

> 33.19472°N, 87.52420°W; approximately 150–200 m from damage-path centerline

Both halves restate the row, so nothing moved and the semicolon stays. The text
layer of the file prints each pair of coordinates one line below its
videographer. The row was read by the order of the three pairs and of the three
distances.

### The place of the four panels

Dossier `tuscaloosa-birmingham-2011`, observations `rosolowski-2022-panel-a`, `rosolowski-2022-panel-b`, `rosolowski-2022-panel-c`, `rosolowski-2022-panel-d`, field `place`.

Source: the same paper, the caption of Figure 8 on PDF page 13.

The source gives

> Image sequence showing the Tuscaloosa tornado as it passed just north of the observer

The string before

> Source-associated roadside/parking-lot view; reported camera context is retained separately.

The value now

> Source-associated roadside/parking-lot view

The basis note now

> Partial published appearance, with no calibrated frame viewpoint. The reported camera context is retained separately.

The caption names no road and no parking lot. The value is the museum's
description of what stands in front of the tornado in the four panels, so it
gives a place its source does not name. The clause after the semicolon pointed
to the row of the reported viewpoint. Before this version the basis note read
"Partial published appearance; no calibrated frame viewpoint." The dossier
version of December 26, 2026 gives the four rows the place of the caption, and
[its record](corrected-places-tuscaloosa-2026-12-26.md) quotes it.

## What the sort found

1. None of the 24 values is a quotation. Nineteen restate dates or places their
   source gives, in the museum's words, and five give a place their source does
   not name in full (finding 4). The comparison above is one of content, and the
   only byte comparison is between a value before and after its move.
2. Seven semicolons stay inside five values, because each separates two things
   the source reports: one in the NIST publication time, two in the Barbe event
   time, two in the Mercy event time, one in the Tonkawa place and one in the
   Moore event time.
3. Some values hold qualifiers the museum wrote inside them: "associated by the
   source caption", "setup bound", "with contextual year 2011", "with inferred
   year 2012", "with month precision", "with year precision", "as described by
   NWS" and "Source-associated with". The Barbe article prints no year beside
   "mid-August", "early October" or "April 15", so both years in that value are
   the museum's reading. The DVIDS caption prints no year either, so 2011 in that
   value is also the museum's reading. Six of the eight stand inside a value or
   begin it, where taking one out would rewrite the value. Two end the first
   clause of a value, "associated by the source caption" and "as described by
   NWS", and could be cut the way a note was. The sort cut each string where a
   second clause or sentence began and left both. All eight stayed. The Joplin
   and Moore versions reviewed on December 27, 2026 UTC move the two that end a
   clause.
4. Five Greensburg rows give "Comanche and Kiowa Counties, Kansas" as their
   reported place while their own source names one of the two counties or
   neither. In those rows the value is the setting of the event and not the place
   that source reports. The note beside those five values still says that places
   are retained as described by the source. A wording recast cannot correct that.
   The dossier version of December 26, 2026 corrects the five, and
   [its record](corrected-places-2026-12-26.md) quotes the source of each.
5. Two basis notes now say nearly the same thing in two sentences, the Moore
   place and the Joplin satellite place. A move keeps every word of the note that
   stood there and adds the moved one after it. The Moore and Joplin versions
   reviewed on December 27, 2026 UTC reword the two notes.
6. The sort took only strings that held a semicolon. By a reading of each value
   that holds more than one sentence, 24 other reported values of four of the
   dossiers still end in a sentence of the museum's own, 16 in Joplin, 5 in
   Blackwell, 2 in Moore and 1 in Udall. One is the capture time of the debris
   photograph, "July 4, 2011, labeled Date Taken by DVIDS. Capture time-of-day
   and timezone unestablished." Three event times of the Moore dossier are plain
   strings that hold a semicolon and have no `reported` field. None of these
   changed. The versions reviewed on December 27, 2026 UTC move the 24 and leave the
   three plain strings.
7. In the Tuscaloosa dossier one more semicolon stays inside a value, between the
   coordinates and the distance of the reported viewpoint. The places of the
   four panels are four more values that give a place their source does not
   name. Thirty event times of that dossier are plain strings with no `reported`
   field. Eighteen hold a second sentence or a semicolon, and three of those
   hold a semicolon. None of the 30 changed. The dossier version of December 26,
   2026 corrects the four panels and rewords the second sentence of eight event
   times, which began in lower case.

## Responses

| Address | Status | Bytes | SHA-256 |
| --- | --- | --- | --- |
| <https://www.nist.gov/feature-stories/joplin-tornado-calamity-and-boon-resilience-10-years> | 200 | 125,844 | `5f8c15b335b344e5197e3fa6b7ad95eb553cc4c35218a5b7e55154b4c17cbe60` |
| <https://www.dvidshub.net/image/423630/removing-joplin-tornado-debris-july-4> | 200 | 70,729 | `d58788f9f4bc3dcb8c6faa83d62d465badd9e260e2d4cf8b3fe84924c7058010` |
| <https://www.ebi.ac.uk/europepmc/webservices/rest/PMC6179717/fullTextXML> | 500 | 0 | none |
| <https://www.mercy.net/newsroom/mercy-hospital-joplin-quick-facts/> | 200 | 121,586 | `79f19584b766cd0751cf9ec3c1dd7604de97fc5e60515bff51e3b1cc5ab283b6` |
| <https://science.nasa.gov/earth/earth-observatory/tornado-in-joplin-missouri-50755/> | 200 | 308,121 | `261c0e004d933f4dd9f5068e5a78133804a2cc5b90873fa4b4a6f7884d04e953` |
| <https://www.weather.gov/ict/udall_stormreport> | 200 | 63,264 | `5d90d78e20c1f4469da1d07e68c4007b32d4c4b1af9a901aa88495c283b4f95e` |
| <https://www.weather.gov/oun/events-20130520> | 200 | 185,132 | `73956a89a917e30b0aa8d01db681a0124f3d551d63d8619384f53ed20c2a4a7a` |
| <https://www.weather.gov/media/ddc/Greensburg_1year_later.pdf> | 200 | 509,103 | `010ea08b232e8c764b6f9e1348484ac1d0767ef265a7fcd45dfe5502b8c30a80` |
| <https://www.weather.gov/media/ddc/2017%20Spring%20Final.pdf> | 200 | 2,805,700 | `90c23914df0a25aa22bc717387c4329c675a3597cff684acaf21bf4caec49bdb` |
| <https://www.weather.gov/media/directives/010_pdfs_archived/pd01005011a.pdf> | 200 | 205,427 | `5ff78bf167bbd26ec7c4adfac6212a6c2894b4885aa292d7cde6d4ab7a39a112` |
| <https://www.greensburgks.org/1258/2007-EF5-Tornado> | 200 | 84,774 | `525a8ee52202c5767dcde2da5fc1837e55261efb6cc09b0c8356ea4b7ff41b66` |
| <https://response.epa.gov/site/site_profile.aspx?site_id=2948> | 200 | 71,723 | `3e7feb2a17d683bea98a74822a1879b4e13f3b5b7be10e25bcc5b61350f5906a` |
| <https://www.weather.gov/ddc/greensburgfiveyear> | 200 | 50,299 | `e7def09d2734c302545d7a0f78e4d2b41c6551fa7e513c993f6e657b50babe29` |

Requested for the Tuscaloosa section. The byte count of the capture is that of
the response as served, which was compressed.

| Address | Status | Bytes | SHA-256 |
| --- | --- | --- | --- |
| <https://twister.caps.ou.edu/papers/Oliveira_Xue_RobertsBAMS2022.pdf> | 200 | 5,600,639 | `d495402ae2f2b6b883ba4517c89fa83d8158c7a969fad26a5e56b8417f06161a` |
| <https://www.usgs.gov/media/images/tuscaloosa-birmingham-tornado-scar-april-2011> | 403 | 0 | none |
| <https://web.archive.org/web/20251217002728id_/https://www.usgs.gov/media/images/tuscaloosa-birmingham-tornado-scar-april-2011> | 200 | 12,425 | `56a5073a8fe6fb85538a7fa80073fe4dcdfad9caea49b51a83cdbd4036d95da6` |
