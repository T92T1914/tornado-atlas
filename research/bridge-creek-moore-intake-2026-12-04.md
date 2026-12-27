# Bridge Creek and Moore, May 3, 1999: source intake

This record lists what the public record holds for the tornado NWS Norman calls
A9, the F5 that crossed Bridge Creek, south Oklahoma City, Moore, Del City and
Midwest City on May 3, 1999. It says what each source is, whether it answered,
and on what basis each image could be reused. It publishes nothing. No storm
page, exhibit or data file for this tornado exists in the museum, and this
record does not start one.

The page, the KML, the reports and the sample images were fetched on December
4, 2026 from 16:01:36 to 16:07:12 UTC, and the DOIs were resolved by 16:17 UTC.
Sizes and SHA-256 hashes are of the bytes received then. The files themselves
stay outside the repository.

## The NWS Norman event page

[NWS Norman, "The Great Plains Tornado Outbreak of May 3-4, 1999"](https://www.weather.gov/oun/events-19990503)
answered 200 with 453,366 bytes, SHA-256
`b883023a3450b655eccfb297faa2ec53b5227cd51634d6c9f8f8068ac8319962`. It holds
the outbreak narrative, tornado tables, a section on each parent storm with a
narrative survey of each tornado, frequently asked questions, radar and
satellite imagery, and photographs.

The page gives A9 in two tables that disagree.

| Table | Time | Length | Width | Rating | Killed | Injured |
| --- | --- | --- | --- | --- | --- | --- |
| Tornado Data tab | 1726 to 1848, with no zone in the row | 38 miles | 1,760 yards | F5 | 36 | 583 |
| Storm Data tab, "Storm A Information", headed "Time (CDT)" | 1823 to 1948 | 38 miles | 1,760 yards, "(max)" | F5 | 36 | 295 |

Both rows run from 2 SSW Amber through far north Newcastle, southwest Oklahoma
City, north Moore and south Del City to west Midwest City. Read as CDT, the
second row starts at 1723 CST, the beginning time Storm Data says was later
changed to 1726 CST. Its 295 injured does not match the 583 of the first row
or of Storm Data. Both rows stay as printed.

Added on December 25, 2026. The zone of the first table stands in the heading
of its column, "Time (CST)", and not in the row. Read as CST, 1726 to 1848 is
the interval the KML gives in UTC.

The narrative survey says F5 damage was found in two areas of Bridge Creek and
that "the maximum width of damage in Bridge Creek was estimated to be 1 mile".
The frequently asked questions say very few places along the path had F5
damage, and explain why a radar wind measured by a Doppler on Wheels near
Bridge Creek does not set a damage rating.

## The survey record

| Source | What it holds | Answered |
| --- | --- | --- |
| [Damage path KML](https://www.weather.gov/source/oun/wxevents/19990503/gis/19990503_overview_filled.kml), linked from the page for GIS users | 58 damage path placemarks in central Oklahoma, 60 polygons in all, colored by parent storm. The A9 placemark reads `ID: A9 F: 5 DATETIME: 3/2326 END_TIME: 4/0048 SOURCE: Detailed survey`, and its geometry is three rings, a main ring of 393 coordinate tuples and two of 4, so 401 tuples counting the closing points. Those times are the table's 1726 and 1848 CST converted to UTC. | 200, 153,447 bytes, SHA-256 `0382939d07a8cb1a34c2a484c8a5c86bb29cfd4f461ed0bbbb6297c3ee3053eb` |
| [Storm Data for the NWS Norman area, May 1999](https://www.weather.gov/media/oun/stormdata/oun199905.pdf) | A9 in four county segments, see below. The Grady County segment notes that its beginning time was changed from 1723 CST to 1726 CST. The summary says the tornado "tracked northeast for 37 miles". | 200, 150,779 bytes, SHA-256 `9bdff26f153612f5cf9b1ea9a416d6c1041bdb26d72cc60ea730918a7ebcfa6b` |
| [NWS service assessment, "Oklahoma/Southern Kansas Tornado Outbreak of May 3, 1999"](https://www.weather.gov/media/publications/assessments/ok-ks99.pdf) | Retrieved and not read past its cover. | 200, 5,061,920 bytes, SHA-256 `585be5dc6078caa33ba0682d9249ebc5f92f84bb3625b868d53ab178f43818cc` |
| [NSSL report linked from the page](https://www.nssl.noaa.gov/about/history/may3rd/noaareport.pdf) | Not available. | 410 Gone |

The four Storm Data segments, as the text extraction in reading order gives
them:

| County | Time, CST | From and to | Length | Width | Rating | Killed | Injured |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Grady | 1726 to 1800 | 2 SSW Amber to 8 ESE Tuttle | 15 miles | 1,760 yards | F5 | 12 | 39 |
| McClain | 1800 to 1812 | 8 N Blanchard to 4 NE Newcastle | 5 miles | 1,320 yards | F4 | 1 | 17 |
| Cleveland | 1812 to 1830 | 6 WSW Moore to 4 NE Moore | 10 miles | 1,320 yards | F5 | 11 | 293 |
| Oklahoma | 1830 to 1848 | 4 S Del City to 2 W Midwest City | 7 miles | 1,320 yards | F4 | 12 | 234 |

They add up to 37 miles, 36 killed and 583 injured, which matches the Storm
Data summary and the first page table except for its 38 miles. The layout
extraction puts stray county labels beside the McClain row, so that row was read
again in reading order. The PDF was not rendered as an image.

Added on December 27, 2026. The PDF was fetched again at 01:00 UTC with the
same bytes. The four rows stand on PDF pages 3 and 4. The line under each row
names tornado A9 and its county, and the times, places and counts read as
above. The PDF prints the two times of a row one under the other with `CST`
after each. The event page was fetched again at 01:23 UTC, now 453,452 bytes
with SHA-256
`e2844b699c600df18e654ebecb85d1dcc3b472526420749fd6b14e66ebf93994`. Both of
its rows for A9 read as above. It says that "The number of injuries was
estimated at 583, based on numbers provided from the Oklahoma Department of
Health, which were then adjusted to account for people assumed to be
unaccounted for." The table with the 295 stands under the sentence "These were
the preliminary reports received by the NWS." The replay takes the four
segments as its chapters.

## Papers

None of the papers in this table was read past its metadata, apart from the
Consensus abstract and excerpts quoted below it. Each DOI resolved through the
DOI handle service and its title, authors and pages come from Crossref
(`logs/s50-r74-doi.log` in the lane records). The publisher's pages refuse
automated requests.

| Paper | DOI | Bearing on A9 |
| --- | --- | --- |
| Speheger, Doswell and Stumpf, "The Tornadoes of 3 May 1999: Event Verification in Central Oklahoma and Related Issues", Weather and Forecasting 17: 362 to 381, 2002 | [10.1175/1520-0434(2002)017<0362:TTOMEV>2.0.CO;2](https://doi.org/10.1175/1520-0434(2002)017%3C0362:TTOMEV%3E2.0.CO;2) | The verification of the outbreak's tornado record, by its title. The event page names its lead author as "NWS General Forecaster Doug Speheger". |
| Marshall, "Tornado Damage Survey at Moore, Oklahoma", Weather and Forecasting 17: 582 to 598, 2002 | [10.1175/1520-0434(2002)017<0582:TDSAMO>2.0.CO;2](https://doi.org/10.1175/1520-0434(2002)017%3C0582:TDSAMO%3E2.0.CO;2) | A damage survey of the Moore part of the path, by its title. |
| Burgess, Magsig, Wurman, Dowell and Richardson, "Radar Observations of the 3 May 1999 Oklahoma City Tornado", Weather and Forecasting 17: 456 to 471, 2002 | [10.1175/1520-0434(2002)017<0456:ROOTMO>2.0.CO;2](https://doi.org/10.1175/1520-0434(2002)017%3C0456:ROOTMO%3E2.0.CO;2) | The radar paper for A9, by its title. Not in the earlier research notes. |
| Wurman, Alexander, Robinson and Richardson, "Low-Level Winds in Tornadoes and Potential Catastrophic Tornado Impacts in Urban Areas", Bulletin of the American Meteorological Society 88: 31 to 46, 2007 | [10.1175/BAMS-88-1-31](https://doi.org/10.1175/BAMS-88-1-31) | Doppler on Wheels winds in A9, from the excerpt below. Not in the earlier research notes. |
| Wurman, "The Multiple-Vortex Structure of a Tornado", Weather and Forecasting 17: 473 to 505, 2002 | [10.1175/1520-0434(2002)017<0473:TMVSOA>2.0.CO;2](https://doi.org/10.1175/1520-0434(2002)017%3C0473:TMVSOA%3E2.0.CO;2) | Not A9. See below. |

The research notes that chose this storm describe Wurman 2002 as a study of
this tornado's multiple vortices. Its abstract, as Consensus returned it, puts
the Doppler on Wheels observations "on 3 May 1999 in northern Oklahoma". Lee and
Wurman 2005, "Diagnosed Three-Dimensional Axisymmetric Structure of the Mulhall
Tornado on 3 May 1999" ([10.1175/JAS3489.1](https://doi.org/10.1175/JAS3489.1)),
name the parent of the Mulhall tornado as "[storm B by Speheger et al. (2002)]"
and say in section 2, as Consensus returned the excerpt, "The evolution and
multiple-vortex structure of this tornado from the single-Doppler radar
perspective has been documented in W02." I take W02 to be Wurman 2002, since
the reference list was not seen, and the abstract points the same way on its
own. Wurman 2002 belongs to a Mulhall intake, not this one.

For A9 itself, the excerpt Consensus returned from Wurman and colleagues 2007
says that peak Doppler wind speeds of 135 m per second "occurred at 32 m AGL in
a tornado crossing Bridgecreek, Oklahoma, at 2354 UTC 3 May 1999", and its
Figure 1 caption gives a range of 1.9 km and "a roughly 350-m diameter
circulation". Those are radar winds and a circulation size at one time and
height. They are not a funnel width. Burgess and colleagues 2002 and this
paper are the two to read in full before any A9 replay.

## Images and their rights

The [NWS use policy](https://www.weather.gov/disclaimer) (200, 41,679 bytes,
SHA-256 `c08c1597ebd52b31e3ba749f76d2217c290dcd16dc894cb4c109655566ecbbd1`)
says the information on NWS pages is "in the public domain, unless specifically
noted otherwise". A credit to someone outside the agency is such a note, so the
policy settles nothing for the items below that carry one. No sampled image
carries embedded creator or copyright metadata.

| Images on the page | Credit on the page | Rights basis | Use |
| --- | --- | --- | --- |
| The A9 photograph, 800 by 553 (SHA-256 `09ca37728a158d5cf66bf8948b0ce3748a018c5d15fc4cd6dfbd553db8141d96`) and 1280 by 885 (`d82921917f71bfcfcbfbfa6eea3d2d38f7439d29084eca8dcdae8baa32d6404a`) | The caption reads "This photo of Tornado A9 was taken near the Bridge Creek, OK area on May 3, 1999 by NWS Norman general forecaster Erin Maxwell." The image itself prints "Photo provided courtesy of Erin Maxwell." | Unresolved. The printed courtesy line reads as a personal photograph lent to the office, and nothing says it was taken in the course of official duties. A web search found the same credit reused on other sites and no agency archive record, and the Wikimedia file page it listed no longer exists (`logs/s50-r74-search.log`). | Link to the NWS page only. Host no copy until the photographer or NWS Norman states its status. |
| The "Tornado Emergency" image, `tornadoemergency600.jpg` | None | NWS page statement. Not opened. | Usable with the NWS credit once opened and checked. |
| Maps drawn for the page: supercell tracks, outbreak paths, feature maps, the time graph and two "Subjectively drawn" surface analyses, 14 files | None | NWS page statement. That the office drew them is an inference from the page. | Usable with the NWS credit and the policy link. |
| The storm reports map, under "SPC Storm Reports Map from May 3-4, 1999" | SPC | Agency material of the Storm Prediction Center, part of the NWS | Usable with the SPC credit. |
| KTLX reflectivity and storm relative velocity frames for storm A, 53 of each from 2119 to 0201 UTC, and 83 and 80 frames for storm B | None. Each frame prints its own radar, UTC time and elevation. | NWS page statement. The frames are WSR-88D display screens. | Usable with the NWS credit. The printed times are the radar's. |
| Terminal Doppler Weather Radar frames for storm A over Oklahoma City, 46 files | None | NWS page statement. The radar serves the airport, so the frames may come from outside the NWS, which the page does not say. | Usable with the NWS credit, with the origin noted as unknown. |
| Outbreak radar loop at 800 by 960 (6,390,103 bytes) and its 320 pixel copy | "Created by Travis Smith of the NSSL" | Unresolved. NSSL is a NOAA laboratory outside the NWS. Whether he was federal staff or worked for a cooperative institute is not stated, so the basis would be NOAA authorship if federal, not the NWS page. | Link only until that is checked. |
| Storm relative reflectivity loop for a parent storm | None | NWS page statement | Usable with the NWS credit. |
| Damage photographs, 38 files and a thumbnail | "Damage Photos Taken by the NWS Norman Forecast Office Staff" | NWS page statement for staff photographs, an inference about each item. Six files are named `kjames01` to `kjames06`, which points to one person and weakens the inference for those six. | Usable with the NWS credit, the six named files only after a check. |
| Aerial damage photographs, 74 files and a thumbnail | "Aerial Damage Photos Taken by Doug Crowley" | Unresolved. The photographer's affiliation is not stated. | Not used. |
| Storm photographs, 17 files | "Storm Photos Taken by the Oklahoma Climatological Survey" | Unresolved. The survey is a state body, not a federal one. | Not used. |
| Photographs of the office during the evening, 10 files | None | NWS page statement | Not needed. |
| Satellite loops made from CIMSS imagery, 3 files (visible, infrared and water vapor) | The loops "were created using imagery provided courtesy of" CIMSS at the University of Wisconsin | Unresolved for the derived images | Not used. |
| Other satellite images, 6 files (a NOAA visible loop, the overshooting tops and dryline images, two GOES-8 images and a NOAA-15 image) | None | NWS page statement | Not needed. |
| SPC outlook images, 3 files hosted by SPC | "image courtesy of SPC publication" and "courtesy SPC" | Agency material of the Storm Prediction Center | Not needed. |
| Environment figures, 6 files hosted by SPC | "courtesy Thompson/Edwards 2000" | Figures from a paper. Unresolved. | Not used. |
| Page banners, 2 files | None | Page design | Not used. |

The overpass talk outlined on the page lists a slide titled "Associated Press
Photo". The slide rows carry no image or link, and the page says the whole
presentation is reproduced at `https://www.weather.gov/oun/safety-overpass`.
It is noted here so no later page takes that photograph for agency material.

## What a later page could stand on

The A9 polygon and its times from the KML, the two page tables, the Storm Data
segments and the narrative survey are agency records and can carry a page about
the path and its damage, with both lengths and both injury counts shown. The
KTLX frames and the agency maps can carry the radar and the setting. Nothing
listed here measures the funnel. The photograph shows it from one place at an
unstated time, and its rights are open, so it cannot be hosted and it cannot
size anything. A replay of the funnel would need Burgess and colleagues 2002
and Wurman and colleagues 2007 read in full and a registered photograph or video
with a known clock and camera position.

## Limits

1. The papers on A9 were identified from metadata, an abstract and excerpts
   only. No claim here comes from their full text.
2. Fetched and checked for embedded metadata: the A9 photograph in both sizes,
   the supercell tracks, outbreak and feature maps, the time graph, one KTLX
   reflectivity and one velocity frame of storm A, two TDWR frames, the
   outbreak radar loop, the storm relative loop, and one or two files each of
   the staff, aerial, storm and office photographs. Of these, the A9
   photograph at 800 pixels, the supercell tracks map, one KTLX frame, one
   TDWR frame and the aerial thumbnail were also looked at. The satellite
   images, the SPC figures, the storm B frames, the "Tornado Emergency" image
   and every other file were counted from the page markup and not opened.
3. The service assessment was retrieved and not read.
4. Whether Erin Maxwell took the photograph on duty, whether Travis Smith was
   then a federal employee, who took the six `kjames` photographs and who Doug
   Crowley is were not asked of anyone. This intake contacts no one.
