# Newcastle and Moore, May 20, 2013: the survey line and the printed times

Recorded on December 28, 2026. Two public files draw the path of this
tornado. The National Weather Service (NWS) office in Norman serves the damage
outlines, and the NOAA Damage Assessment Toolkit serves a center line of 177
positions that makes the loop west of the Moore Medical Center. Neither file
holds a usable time. The times come from the survey team's conference paper,
which ties 15 different minutes between 19:56 and 20:35 UTC to places on the
path. This record lists what each file holds, every time in that paper with
its page, and where the sources disagree. It places no time on the line and
changes nothing in the museum.

## The sources and how they were read

| Source | Copy read |
| --- | --- |
| NWS Norman, [event page for May 20, 2013](https://www.weather.gov/oun/events-20130520) | 185,123 bytes, SHA-256 `40d3cd435307671f21c174782c1a22c9d332394b6c25befe003cbcf5b2128703` |
| NWS Norman, ["KML file for the Newcastle-Moore tornado damage path only"](https://www.weather.gov/source/oun/wxevents/20130520/gis/20130520-storm_survey_pathonly.kml), linked from that page | 15,583 bytes, SHA-256 `93745b7b86ff088a931b890df2b94a4f6a1f088b26dfb331019d56aba2027cc1`. The server dates it September 16, 2016. It is a zip file under a `.kml` name, and its one member `doc.kml` has 58,838 bytes, SHA-256 `081f3bc4285aaacae9da4e74250e8f82af750a9c41ed6503ebb48a8d356fbd0e` |
| NOAA Damage Assessment Toolkit, [layer 1, "Damage Lines SDE"](https://services.dat.noaa.gov/arcgis/rest/services/nws_damageassessmenttoolkit/DamageViewer/FeatureServer/1), [object 45542](https://services.dat.noaa.gov/arcgis/rest/services/nws_damageassessmenttoolkit/DamageViewer/FeatureServer/1/query?where=objectid%3D45542&outFields=*&outSR=4326&f=json) | 9,992 bytes, SHA-256 `714aad5096887cd1e1b826cae0c4dda29da693d3b8b5c36ac40c963bb9c15e27` |
| Ortega and colleagues, "Damage Survey and Analysis of the 20 May 2013 Newcastle-Moore EF-5 Tornado", [paper 828 of the 94th Annual Meeting of the American Meteorological Society](https://ams.confex.com/ams/94Annual/webprogram/Paper241554.html), 2014 | The extended abstract, 1,027,143 bytes, SHA-256 `d8a7459bb5d19cd34a232389834124a5c6e39381ba0452bad9105e0150301e4c`. The whole text was searched for times and sections 1 to 3 were read. Table 2 is an image and was read from the drawn page |
| Kurdzo, Bodine, Cheong and Palmer, Monthly Weather Review 143, issue 7: 2711 to 2735, 2015, [DOI 10.1175/MWR-D-14-00357.1](https://doi.org/10.1175/MWR-D-14-00357.1) | Passages of sections 2 and 4c through the Consensus paper service. The publisher answered 403, and the whole paper was not read |
| Kurdzo and colleagues, [paper 11A.3 of the 27th Conference on Severe Local Storms](https://ams.confex.com/ams/27SLS/webprogram/Manuscript/Paper254223/sls_2014_kurdzo.pdf), 2014 | 5,507,706 bytes, SHA-256 `72e6b57894191c8281cf225e1e4f34bc80eff4995e1b6f073ca1466bcbe04f24`. Searched for times, lengths and the loop |
| Burgess and colleagues, [paper 11A.4 of the same conference](https://ams.confex.com/ams/27SLS/webprogram/Manuscript/Paper254477/SLS27_May20_paper.pdf), 2014 | 719,787 bytes, SHA-256 `587777d77792c0effffb376a4079c8e3c5839059a0ad38cdc49a4b245247d40b`. Searched the same way |
| Atkins and colleagues, Bulletin of the American Meteorological Society, 2014 | As the [record of November 25, 2026](atkins-moore-funnel-damage-2026-11-25.md) gives it |
| Storm Data, the county records `451537` and `451572` | As the [Moore foundation record](moore-foundation-2026-10-19.md) gives them |
| Local storm reports of NWS Norman, from the [Iowa Environmental Mesonet](https://mesonet.agron.iastate.edu/geojson/lsr.geojson?sts=201305201900&ets=201305202200&wfos=OUN) | The report for Newcastle at 19:56 UTC, as product `201305230158` of the evening of May 22 corrected it |

The two geometry files were fetched twice within a few minutes and had the
same bytes both times. The layer can be edited and its object says it was last
edited on August 26, 2026, so a later answer may differ.

## The damage outlines of the NWS file

The file holds 13 polygons and no line. Each has one ring.

| Rating | Polygons | Positions | Area |
| --- | --- | --- | --- |
| EF0 | 1 | 169 | 18.47 square km |
| EF1 | 1 | 215 | 12.84 square km |
| EF2 | 2 | 302 and 12 | 6.64 and 0.006 square km |
| EF3 | 1 | 288 | 3.85 square km |
| EF4 | 6 | 125, 80, 19, 16, 11 and 11 | 1.25 square km together |
| EF5 | 2 | 12 and 19 | 0.0015 and 0.0020 square km |

The areas are computed on a plane around 35.3 degrees north. The fields give
no path length, width or comment. "Date of Damage" reads 20:00 UTC on 12 of the
polygons and 00:00 UTC on one of the EF5 polygons. Neither is the time at
which the tornado reached the place. The event page calls the path on its own
map preliminary, and the file does not say which edition of the survey it
holds.

## The center line of the survey layer

A search of the layer for May 20 and 21, 2013 returns 11 lines. Four come from
NWS Norman, and one of those crosses Newcastle and Moore. It is object 45542.

| Property | Value |
| --- | --- |
| Comment | "Re-analysis of the convergent centerline, with loop added to the west of Moore Medical Center, confirmed by mobile PX-1000 radar data.  -gs" |
| Geometry | One path of 177 positions in WGS 84 |
| First position | 97.677511 W, 35.258020 N |
| Last position | 97.400703 W, 35.340877 N |
| Length | 28.18 km, which is 17.51 miles, summed over the steps on the WGS 84 ellipsoid. The field `length` says 17.51. On a sphere the sum is 28.14 km, and the distances below are taken on that sphere |
| Steps | 13 to 1,102 m, with a median of 129 m |
| Rating, width and wind | Not given. The fields hold `N/A` and -99 |
| `starttime` and `endtime` | May 20, 2013 at 19:04 UTC and August 13, 2013 at 19:04 UTC |

The two time fields are not the times of the tornado, because the first is 52
minutes before the official start and the second is 12 weeks after it.

The line starts southwest of the official path. It enters the EF0 outline 5.33
km from its first position, at 97.63084 W, 35.28675 N, and ends inside that
outline after another 22.82 km. The part before the outline is about as
long as the stretch of earlier damage that Atkins and colleagues found, up to
5.2 km southwest of the start.

The line crosses itself once, at 97.495143 W, 35.333150 N, 19.17 km and again
19.30 km from its first position. The loop is therefore 128 m long along the
line. A place near it has two distances along the line, so a time there has to
be placed by its distance and not by the nearest position.

## Every time in the survey paper

The paper prints times in UTC and to the minute. The page is the number at the
foot of the page.

### On the official path

| UTC | Place | Page |
| --- | --- | --- |
| 19:56 | Start, along State Highway 37 near Interstate 44 (page 3), south of the highway along Long Drive in north Newcastle (page 6) | 3 and 6 |
| 20:00 | Entered a neighborhood along N.W. 36th St., just south of the Canadian River | 7 |
| 20:03 | Crossed the Canadian River at Interstate 44 | 3 |
| 20:05 | Greatest width, "Just after the Canadian River" | 3 and 10 |
| 20:08 | Just west of S. May Ave., south of S.W. 149th St. | 7 |
| 20:13 | A home along S. Virginia Ave. | 7 |
| 20:15 | Two oil drilling and storage facilities, just before S. Western Ave. | 7 |
| 20:17 | Two homes a few blocks east of Briarwood Elementary School | 3 |
| 20:17 to 20:20 | The neighborhoods between Briarwood and Plaza Towers elementary schools | 3 |
| 20:18 | The center line of greatest damage crossed S. Santa Fe Ave. near S.W. 15th St. | 8 |
| 20:19 | Plaza Towers Elementary School | 8 |
| 20:20 | A neighborhood south of S.W. 4th St. and S. Telephone Rd. | 8 |
| 20:23 | The loop near S.W. 4th St. and S. Telephone Rd. | 3, 4 and 8 |
| 20:23 | Turned east over Interstate 35 | 9 |
| 20:24 | Turned back to the east at Interstate 35 | 4 |
| 20:24 | Between S. Broadway St. and Tower Dr. | 9 |
| 20:30 | Approached S. Sooner Rd. | 4 |
| 20:35 | End, about 5 km west of Lake Stanley Draper (page 4), in a tree line 230 m east southeast of a farm on S. Air Depot Rd., between S.E. 119th and S.E. 134th St. (page 9) | 4 and 9 |

Only some of these are crossings of a named line. The river at Interstate 44,
Santa Fe Avenue and Interstate 35 are. At May Avenue, Western Avenue and Sooner
Road the paper times a place beside the road.

### Before the official start

| UTC | What the paper ties to it | Page |
| --- | --- | --- |
| 19:45 | First damage, west of State Highway 76 along N.W. 16th St. | 4 |
| 19:45, 19:50 and 19:54 | Volumes of the test radar KCRI, in Table 2 | 5. The first also on 6 and the last on 4 |
| 19:47, 19:51 and 19:56 | Volumes of the radar KTLX, in Table 2 | 5. The last two also on 6 |
| 19:45 to 19:56 | Velocities of the airport radar TOKC for the same six times, in Table 2 | 5 |
| Just before 19:53 | A brief debris cloud on television video | 6 |
| A few seconds after 19:53 | A small and very short vortex on the ground, just west of Rockwell Ave. | 6 |
| 12 seconds before 19:56 | A larger condensation funnel and then the tornado | 6 |

The paper gives these ranges as well: few surveyed structures between 20:01
and 20:08, a narrowing path from about 20:21, and a wider radar beam between
20:21 and 20:35 (pages 10 and 11).

## Where the sources disagree

| Subject | Values | Sources |
| --- | --- | --- |
| The loop | 20:23 | Ortega and colleagues, pages 4 and 8 |
| | 20:21:37 to 20:23:17 | Kurdzo and colleagues (2015), section 4c |
| | Between 20:23 and 20:24 | The same paper, section 2, and their conference paper |
| | About 20:22, when the tornado "briefly became stationary" | Burgess and colleagues, paper 11A.4 |
| Length of the loop | 128 m along the survey line | Computed here |
| | About 0.5 km in the PX-1000 track | Kurdzo and colleagues (2015), section 4c |
| Turn at Interstate 35 | 20:24 and 20:23 | Ortega and colleagues, pages 4 and 9 |
| Start | 19:56 | Storm Data, the NWS page and every paper listed here |
| | Damage from 19:45, all rated EF1 or lower | Ortega and colleagues, page 4 |
| End | 20:35 | Storm Data, the NWS page and the papers that print an end |
| | "LIFTED AROUND 336 PM", which is 20:36 UTC | The local storm report |
| Path length | 22.28 km | Storm Data, as Ortega and colleagues give it on page 1 |
| | 22.3 km | Ortega and colleagues, page 4 |
| | 23 km | Kurdzo and colleagues, and Burgess and colleagues |
| | 23.25 km | Atkins and colleagues |
| | About 14 miles, 22.5 km | The NWS page |
| | 20 miles, 32 km, called an estimate | The local storm report |
| | 22.82 km inside the EF0 outline | Computed here from the survey line |
| Greatest width | 1,737 m | Storm Data, as Ortega and colleagues give it on page 1 |
| | "nearly 1740 m", and up to 1,740 m | Ortega and colleagues, page 7, and Burgess and colleagues |
| | 1.74 km | Atkins and colleagues |
| | 1.7 km | Kurdzo and colleagues |
| | 1,900 yards, 1,737 m, in its table of tornadoes, and 1.1 miles, called preliminary, in its summary | The NWS page |

The widths agree within their rounding. The lengths do not, and no source read
here explains the difference. Kurdzo and colleagues (2015) say their radar track
is offset from the damage path by about 30 m in each direction near the loop.

## Terms

The [NWS disclaimer page](https://www.weather.gov/disclaimer), read on December
28, 2026, says that the information on NWS web pages is "in the public domain,
unless specifically noted otherwise". The event page and the path file note
nothing else about the path. The survey service states no license. Its
description calls its data "still considered preliminary" and names Storm Data
as the place of the official figures. The papers are the publisher's or the
authors' text, so this record keeps short quotations and no figure.

## What this record leaves open

1. It places no time on the line. Which line carries the times, and how a
   place becomes a distance along it, is for a design note.
2. The initials in the comment are not explained in the layer. The survey paper
   lists Greg Stumpf among its authors, and Kurdzo and colleagues (2015) cite
   G. J. Stumpf for the question whether the tornado made a loop. That the
   comment is his is an inference.
3. The figures of the survey paper were not measured. Figure 9 plots the TOKC
   velocities against time, and no value was read from it. The whole text of
   Kurdzo and colleagues (2015) was not read.
4. The width of the outline depends on the direction taken for the line at each
   place, so no width computed from the file is given here.
