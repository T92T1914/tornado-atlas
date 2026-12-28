# Source material and attribution

The software license covers original project code and documentation. Source datasets, documentary footage, quoted material and other third-party content retain their applicable rights and terms. Inclusion here does not imply endorsement by NOAA, the National Weather Service, a creator or a research institution.

## El Reno geometry

Publisher: National Weather Service, Norman, Oklahoma.

* [Event account and geographic downloads](https://www.weather.gov/oun/events-20130531)
* [Original KMZ](https://www.weather.gov/source/oun/wxevents/20130531/gis/ElRenoTornadoPath_final.kmz)
* Retrieved September 20, 2026; original SHA-256 `3a6fb5a007e5fab120d844e8c34136fff6cbf8f65b890ba09bdadb4bc630fdce`.
* GeoJSON adaptation: original longitude and latitude retained, altitude omitted for a 2D map. KML time labels interpreted as PM CDT from the accompanying chronology. Timeline points sorted by time. No smoothing or new observations added.

The preview displays a whole-event outline, center path and published timed positions. The shaded outline is not an instantaneous funnel shape or a spatial map of intensity.

The original NWS geographic data is public-domain government material, excluded from the project's copyright claim. The [NWS use policy](https://www.weather.gov/disclaimer) distinguishes its data from licensed third-party imagery and permits adaptation that is not represented as an official government product. This preview is an independent adaptation. Policy checked September 20, 2026.

## Video sources

The catalogue records titles, links, access scope and short original research notes. It does not bundle videos, thumbnails or transcripts.

* [Pecos Hank](https://www.youtube.com/@PecosHank)
* [TornadoTRX](https://www.youtube.com/@tornadotrx/videos)
* [Swegle Studios](https://www.youtube.com/@SwegleStudios/videos)

An uploader may credit other camera operators. As the shot register expands it must preserve those credits and document a reuse basis before third-party media becomes an exhibit asset.

## El Reno damage photographs

The exhibit includes photos 1 through 9 of structures and infrastructure from the **Damage Photos** section of the [NWS event account](https://www.weather.gov/oun/events-20130531). That section explicitly identifies the photographs as taken by NWS/NOAA personnel during the damage survey. This attribution is specific to the survey set; other photographs on the event page have separate photographer credits and are not bundled here.

* Credit: NOAA / National Weather Service survey personnel.
* Reuse basis: public-domain government material under the [NWS use policy](https://www.weather.gov/disclaimer), checked September 20, 2026. Excluded from this project's copyright claim. No government endorsement is implied.
* `exhibits/el-reno-2013/damage.json` records each original URL, SHA-256, byte length, dimensions, retrieval time, location description and caption rating.
* Original JPEG bytes are preserved at `web/assets/el-reno-2013/`. Images are resized only by the browser for display. Captions are short project paraphrases attributed to NWS.
* Camera coordinates and capture times have not been verified. The distributed JPEG files contain no EXIF tags; their absence does not establish when or where the photographs were taken.

The separate 3D form study uses original procedural graphics. It incorporates no creator footage, textures or third-party 3D assets. Its geometry is illustrative and is not derived from the NWS damage rating or footprint.

## Catalogue records and map context

The public preview includes normalized NOAA NCEI Storm Events records for every year from 1950 through 2025, using the latest annual publisher revisions available at import on September 20, 2026. Each record retains its source locator and revision hash. Original government source material is excluded from the project's copyright claim. Full raw annual files and original rows remain in the local archive. Event narratives are included; episode narratives are not included in the browser bundle.

Made with [Natural Earth](https://www.naturalearthdata.com/about/terms-of-use/). Its public-domain 1:110m countries dataset supplies 177 geographic features. Coordinates are retained; attributes are reduced to display names. These are modern boundaries for orientation, not a reconstruction of historical jurisdiction.

* [Original GeoJSON](https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_110m_admin_0_countries.geojson)
* Retrieved September 20, 2026; SHA-256 `6866c877d39cba9c357620878839b336d569f8c662d3cfab4cb1dbe2d39c977f`.
* Terms checked September 20, 2026. No map tiles, external map fonts or tracking service are required.

## El Reno storm photographs and remembrance

The two storm photographs are by **Daniel Rodriguez**, licensed under
[Creative Commons Attribution 2.0](https://creativecommons.org/licenses/by/2.0/):

* [El Reno EF-5 Tornado Wedge](https://commons.wikimedia.org/wiki/File:El_Reno_EF-5_Tornado_Wedge.jpg), originally published on Flickr, stored as `storm01.jpg`.
* [El Reno EF-5 Tornado](https://commons.wikimedia.org/wiki/File:El_Reno_EF-5_Tornado.jpg), originally published on Flickr, stored as `storm02.jpg`.

The original bytes are preserved and checked against the SHA-256 values in
`exhibits/el-reno-2013/storm-photos.json`. The browser scales them for display.
No endorsement is implied. The filenames preserve a superseded rating; this
exhibit uses the final EF3 damage rating. Their camera clocks are not treated
as registered event times. Credit, source and license links appear beside each
image, including when the page runs locally.

The remembrance section transcribes public names with per-person links. It
does not reproduce obituary prose or portraits. Its source scope and access
limits are documented in [the history notes](docs/el-reno-history.md).

## El Reno timeline radar

Twelve full frames from the [NWS NWRT animation](https://www.weather.gov/images/oun/wxevents/20130531/radar/NWRT_20130531_ElReno.gif)
are preserved as PNGs in `web/assets/el-reno-2013/radar/`. Credit: NOAA / National
Weather Service. The [NWS event page](https://www.weather.gov/oun/events-20130531)
publishes the radar loop. The [NWS use policy](https://www.weather.gov/disclaimer),
checked September 20, 2026, supplies the public-domain reuse basis for this
government imagery. No third-party credit is attached to this loop.

The original GIF's SHA-256, selected frame indices, transcribed filename times,
PNG hashes and complete transformation note are in
`exhibits/el-reno-2013/timeline-media.json`. Complete composited frames were
exported without cropping or recoloring. Credit and timing assumptions appear
beside the image. This is an independent exhibit, not an official NWS product.

## Community source links

The community section uses original short summaries and links to discussions,
a blog and primary records. It does not reproduce Reddit comments, user images,
blog tables or figures from the survey paper. Source titles remain attributable
to their publishers. The review scope is stored in `community.json` and the
[community methods note](research/community-discussions-2026-09-20.md).

## Mainland China source cases

`web/china-cases/index.json` is adapted from Zhang, Y., G. Fang, W. Pang, J. Cao, S. Cao and Y. Ge, *Tornado database in China mainland from 2003 to 2019*, version 2, 4TU.ResearchData, [doi:10.4121/19801633.v2](https://doi.org/10.4121/19801633.v2), under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The creators are Yi Zhang, Genshen Fang, Weichiang Pang, Jinxin Cao, Shuyang Cao and Yaojun Ge.

Changes: the Data sheet's case label, recorded date, start and end time, geocoded position and EF value are kept. The time notes, the Chinese and English locations and both damage description columns are left out. The dataset's Parameters sheet says they come from the Yearbook of Meteorological Disasters in China, and that the English locations are translated from it. I found no reuse terms for the yearbook on its publisher's pages or in web searches, and the only general notice on those pages is a website footer that reserves all rights. The [record of the yearbook's reuse terms](research/yearbook-reuse-terms-2026-11-22.md) lists what was read. Clock times stored as fractions of a day are shown as hours and minutes. This is not a publication of the dataset's authors or an endorsement by them. The [record of the international datasets' reuse terms](research/international-reuse-terms-2026-11-21.md) holds the license reading.

## Preserved source downloads

Raw NOAA NCEI and JMA downloads remain outside version control in `data/`. The mainland China source file is not committed either. Its MD5 and SHA-256 are recorded in `atlas/china.py`, and `publish-china` refuses any other bytes. Their provenance is preserved locally. The software's license is not a license for arbitrary third-party content discovered during research.
# NWS damage survey attributes

`exhibits/el-reno-2013/survey-response.json` preserves a bounded public response
from the [NOAA/NWS Damage Assessment Toolkit](https://services.dat.noaa.gov/arcgis/rest/services/nws_damageassessmenttoolkit/DamageViewer/MapServer).
The accompanying `survey-source.json` records the query, date, SHA-256 and
selection counts. These are government survey attributes, not a transfer of
rights to third-party photographs. The query excludes image links, comments,
names, device identifiers and casualty fields. NWS identifies the survey data
as preliminary. Original coordinates and labels remain available for checking.

# El Reno Survey Project camera metadata

`exhibits/el-reno-2013/camera-marshall-literal.txt` preserves the selected
22-record numerical Tim Marshall track from the
[project's published metadata](https://el-reno-survey.net/ted/ted-elreno-metadata.js).
Credit: El Reno Survey Project and Tim Marshall. The adjacent `cameras.json`
records the full-source hash, excerpt hash, original locator and retrieval date.
Only the factual time, coordinate and azimuth subset is included. The full
viewer implementation, videos and photographs are not republished. This
project's software license does not grant rights to the survey project's media.

## Linked NWS survey attachments

The El Reno damage explorer links 45 original photographs at their NOAA/NWS DAT
attachment URLs. These files are not bundled in the repository. The preserved
attachment response and manifest retain original IDs, filenames, sizes and
source URLs, with exact parent joins to the survey records. Individual
photographers and capture times are not identified in this metadata. Hosting
by NOAA/NWS is not presented as proof that every attachment is public domain.
The project claims no copyright in these photographs or transfer of their
reuse rights. Source links and missing-credit information remain visible.

The September 11 Photo Collection Map was inspected as a design reference.
Its photographs, map imagery and implementation are not included here.

## USGS reference geography

The path and survey maps optionally request current USGSTopo and
USGSShadedReliefOnly images from The National Map. These are external reference
layers, not preserved 2013 basemaps. USGS describes the service's underlying
government datasets as public domain. Service metadata and attribution are
linked beside the controls. Historical evidence remains usable if that service
cannot be reached.

## MODIS landscape comparison

The source GIF and two decoded PNG frames in
`web/assets/el-reno-2013/modis-comparison*` come from
[Scott Bachmeier's CIMSS comparison](https://cimss.ssec.wisc.edu/satellite-blog/archives/13130).
Provided courtesy of Space Science and Engineering Center, University of
Wisconsin-Madison. Their [reuse terms](https://www.ssec.wisc.edu/disclaimer/)
permit noncommercial use with attribution. These assets are excluded from the
software's MIT license. Commercial reuse needs separate permission from SSEC.
The original view, browser framing and annotation are preserved. Hashes, dates,
the original URL and interpretation limits are in `documentary.json`.

## Archived NWS warnings

Seven original NWS text products are preserved under `research/evidence/`.
Iowa Environmental Mesonet is the archive provider. Each product retains its
issue time, original wording, source URL and SHA-256 in the exhibit manifest.
The modern museum does not issue warnings or update these historical products.

## Joplin documentary assets

`web/assets/joplin-2011/storm.jpg` is Daniel Friskey's photograph, obtained from
[Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Joplin,_Missouri_tornado_of_2011.jpg)
under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
The original bytes are preserved. The photograph retains that license and is
excluded from the software's MIT license. Its exact viewpoint and capture time
have not been registered.

`web/assets/joplin-2011/damage.jpg` is credited to NWS Springfield by its
[Commons source page](https://commons.wikimedia.org/wiki/File:22_May_2011_Joplin_tornado_damage.jpg),
which identifies it as public-domain government work. Its original NOAA link
is unavailable. The unchanged copy retains the source and the capture-date
qualification shown on the page.

The preserved July 2011 NWS service assessment in `exhibits/joplin-2011/`
includes third party imagery. It is not placed under the software's MIT
license, and its source and hash are in the adjacent manifest. Its Figure 1
track map is no longer hosted, because the report does not say who holds the
rights to the map beneath it. The page links to that figure in the NWS report
instead. The Joplin segment map that replaces it is drawn by this project from
three NOAA NCEI Storm Events records, as `docs/joplin-segments-rendering.json`
records.

## Moore response photograph

`web/assets/moore-2013/bruce_command.jpg` is the complete JPEG published with the [NWS Norman Decision Support account](https://www.weather.gov/oun/events-20130520#idss). Its caption credits Bruce Thoren, NWS, and identifies Wednesday, May 22, 2013. The [original JPEG](https://www.weather.gov/images/oun/wxevents/20130520/bruce_command.jpg) is preserved unchanged at 2,592 by 1,936 pixels, 1,669,372 bytes, SHA-256 `b08b9dea73be54a692887caf361d262858561e8e8f4d912518a8dc8737e78281`.

The item uses the [NWS agency-material policy](https://www.weather.gov/disclaimer) with attribution. This basis does not cover the event page's separately credited courtesy photographs. No government endorsement is implied. The caption supplies a reported day, not a calibrated exposure clock or camera position. Later editing metadata does not replace that date. The [response reading note](research/response-reading-2026-10-30.md) records the inspected source and item limits.

## Greensburg source links

The Greensburg account paraphrases attributable agency text and preserves two normalized NOAA NCEI county records. Its two recovery-photo routes link to the original NWS gallery objects. Their hosting, captions and archive custody do not establish each image's photographer or reuse rights. No Greensburg image, film or derivative is hosted by this addition. The [foundation note](research/greensburg-foundation-2026-11-01.md) identifies the source versions, selected reading and unresolved rights.

## Bridge Creek and Moore replay sources

`exhibits/bridge-creek-moore-1999/19990503_overview_filled.kml` is the [damage path file](https://www.weather.gov/source/oun/wxevents/19990503/gis/19990503_overview_filled.kml) of the National Weather Service, Norman, Oklahoma, kept unchanged at 153,447 bytes with SHA-256 `0382939d07a8cb1a34c2a484c8a5c86bb29cfd4f461ed0bbbb6297c3ee3053eb`. It was retrieved on December 4 and on December 23, 2026 with the same bytes. The replay build reads the outline of the tornado the file labels A9 and changes no coordinate. The file carries no credit to anyone outside the agency. It is used with attribution under the [NWS use policy](https://www.weather.gov/disclaimer), and no government endorsement is implied.

`exhibits/bridge-creek-moore-1999/reference-lines.json` is an extract of seven files of the 2010 TIGER/Line&reg; Shapefiles of the U.S. Census Bureau, retrieved on December 23, 2026. The Census Bureau suggests this citation for the files: 2010 TIGER/Line Shapefiles [machine-readable data files]/ prepared by the U.S. Census Bureau, 2012. TIGER&reg; and TIGER/Line&reg; are registered trademarks of the Census Bureau, used here only to say where the data comes from. The Census Bureau makes no warranty of the accuracy of the data. The boundary information is for statistical data collection and tabulation purposes only, and the lines are not legal land descriptions. The extract keeps 18 features with their coordinates unchanged and lists the address, size and SHA-256 of each file. The [reference line record](research/bridge-creek-moore-reference-lines-2026-12-23.md) quotes the terms the Census Bureau states and says what the extract holds. No endorsement by the Census Bureau is implied.

The build computes estimated positions from the damage path file and the Census extract. Neither source gives those positions. The published bundle `web/events/bridge-creek-moore-1999-bundle.json` carries the outline of A9 as the NWS file gives it and the positions the build computes. It copies no geometry of the Census extract. It names each feature of the extract that a position was placed from, with the digest of its file.

`exhibits/bridge-creek-moore-1999/history.json` takes the times, the places and the counts of killed and injured of four county segments from [Storm Data](https://www.weather.gov/media/oun/stormdata/oun199905.pdf), the edition of the National Weather Service, Norman, for May 1999, with SHA-256 `9bdff26f153612f5cf9b1ea9a416d6c1041bdb26d72cc60ea730918a7ebcfa6b`. It takes two counts of injured from the [event page](https://www.weather.gov/oun/events-19990503) of the same office. Both sources are used with attribution under the NWS use policy, and no government endorsement is implied. The published bundle carries the file unchanged in its member `history`. The repository does not hold the PDF.

`exhibits/bridge-creek-moore-1999/ktlx-lowest-sweeps.json` is kept with this statement, which the file carries word for word. "This file is an extract of 20 volumes of WSR-88D Level II base data of the radar KTLX, from the NOAA NEXRAD Level II archive. NEXRAD on AWS was accessed on December 26, 2026 from https://registry.opendata.aws/noaa-nexrad. The extract is not the original, unaltered NOAA data. It has the angles, the times and the stored velocity bytes of one sweep of each volume near the published damage outline, written as text with their values unchanged. No endorsement by NOAA or affiliation with NOAA is stated or implied." The volumes were read from the bucket `unidata-nexrad-level2`, and the extract lists the object key, the size and the SHA-256 of each. `exhibits/bridge-creek-moore-1999/radar-track.json` gives the position of the radar and two heights of its site from a file of 2025 of the same archive, which it lists with its object key, its size and its SHA-256. The [registry page](https://registry.opendata.aws/noaa-nexrad/) lists the archive as managed by Unidata and gives its terms, which the [note on the radar track](docs/bridge-creek-moore-radar-track.md) quotes. The published bundle `web/events/bridge-creek-moore-1999-bundle.json` carries this statement in its member `radar_track`, word for word. "The radar track of this package is computed from 20 volumes of WSR-88D Level II base data of the radar KTLX, from the NOAA NEXRAD Level II archive. NEXRAD on AWS was accessed on December 26, 2026 from https://registry.opendata.aws/noaa-nexrad. The track is not the original, unaltered NOAA data. It gives two gates of one sweep of each volume and what a rule of the museum places from them. No endorsement by NOAA or affiliation with NOAA is stated or implied." For each of the 20 volumes the member gives the two gates of one pair with their stored velocities, and for each of the 12 placed sweeps the bundle gives a radar point. The replay draws 11 of the 12 radar points and lists all 12, each with its time, the height of the beam and the width of the beam. The page of the event lists the 20 volumes with the time of each sweep. No page shows a stored velocity.
