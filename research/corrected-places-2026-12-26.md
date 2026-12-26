# Corrected places: five rows of the Greensburg dossier

A dossier row gives the place its source reports in a field named `reported`.
All 14 observations of the Greensburg dossier gave `Comanche and Kiowa Counties,
Kansas`, the two counties the tornado crossed. The sources of nine rows name both
counties. The sources of the other five name one of them or neither, so in those
five rows the value was the setting of the event and not a place the source
reports. [The sort of December 25, 2026](reported-value-notes-2026-12-25.md)
found them, as its fourth finding.

The dossier version of December 26, 2026 corrects the five. Each now gives the
place its source names. The basis note beside it keeps its words and gains two
sentences. The first gives the two counties as the setting of the tornado, which
the museum supplies. The second says which of them the source names, if any. No
coordinate was added, and no other reported value of the dossier changed.

`tests/test_corrected_places.py` compares every value and every note below with
the dossier version that made the correction, and every value with the quotation
above it. No test reads a source.

## How a value was set

A corrected value joins only words that stand in the quotation above it. The
comparison ignores capitals and punctuation, because the 2010 example prints its
whole statement in capitals and the gallery writes "Main street" and "Greensburg
Kansas". Where a source names several places, the value gives the ones the
account of the row is about. A quotation may stop before its sentence ends.

The value before was the same in all five rows.

> Comanche and Kiowa Counties, Kansas

So was the basis note before.

> Attributed source text and separate retained record endpoints. No new surveyed point, camera position or continuous track. Places are retained as described by the source.

## The five rows

### `warning-sequence`

Source `nws-ddc-2017`, <https://www.weather.gov/media/ddc/2017%20Spring%20Final.pdf>, printed page 6.

The source gives

> On May 4, 2007 an enormous tornado nearly wiped out the entire town of Greensburg, Kan., causing EF5 damage.

> The tornado also destroyed a dozen homes and a church that were south of town in rural Kiowa County.

The value now

> Greensburg, Kan.

The sentences the basis note gains

> The museum supplies the setting of the tornado, Comanche and Kiowa Counties, Kansas. The article names only Kiowa County.

The article runs from printed page 6 to page 8. Two other articles of the same
newsletter name Comanche County.

### `tornado-emergency-example`

Source `nws-warning-example-2010`, <https://www.weather.gov/media/directives/010_pdfs_archived/pd01005011a.pdf>, PDF page 22.

The source gives

> A TORNADO WARNING REMAINS IN EFFECT UNTIL 1000 PM CDT FOR CENTRAL KIOWA COUNTY

> THIS TORNADO WAS LOCATED 5 MILES SOUTH OF GREENSBURG

> KIOWA KS-

The value now

> 5 miles south of Greensburg and central Kiowa County, KS

The sentences the basis note gains

> The museum supplies the setting of the tornado, Comanche and Kiowa Counties, Kansas. The example names only Kiowa County.

The first place is where the statement puts the tornado at 9:37 p.m. CDT. The
second is the area of the warning.

### `city-count-scope`

Source `city-greensburg-2007`, <https://www.greensburgks.org/1258/2007-EF5-Tornado>, the facts section.

The source gives

> Ten fatalities within Greensburg city limits, one in rural Pratt County and one in Stafford County.

The value now

> Greensburg city limits, rural Pratt County and Stafford County

The sentences the basis note gains

> The museum supplies the setting of the tornado, Comanche and Kiowa Counties, Kansas. The page names neither of those two counties.

### `epa-response`

Source `epa-greensburg-response`, <https://response.epa.gov/site/site_profile.aspx?site_id=2948>, the site profile.

The source gives

> Greensburg in Kiowa County, Kan., with approximately 1,500 residents, was directly hit by an F5 tornado, on a scale of damage from zero to 5.

The value now

> Greensburg in Kiowa County, Kan.

The sentences the basis note gains

> The museum supplies the setting of the tornado, Comanche and Kiowa Counties, Kansas. The profile names only Kiowa County.

The profile says that storms moved through eight counties and names no other
one.

### `recovery-views`

Source `nws-ddc-recovery-gallery`, <https://www.weather.gov/ddc/greensburgfiveyear>.

The source gives

> Looking north on Main street in 2008 - a year after

> May 4, 2007 will remain etched in the minds of many people, not just the citizens of Greensburg Kansas as folks from all over the world helped, in part, the rebuilding of the small western Kansas town.

The value now

> Main Street, Greensburg, Kansas

The sentences the basis note gains

> The museum supplies the setting of the tornado, Comanche and Kiowa Counties, Kansas. The gallery names neither county.

The title, the locator and the first sentence of the account are about the two
views along Main Street. The second sentence is about other captions, which show
other parts of Greensburg. Two media items of the dossier hold the same views and
already gave that street as their place.

## What stays open

1. The nine other rows keep `Comanche and Kiowa Counties, Kansas`. Their sources
   name both counties, and some of those rows are about a smaller place. The row
   on the destroyed homes is about Greensburg and the land south of it. Their
   value is true and wider than the account.
2. The four Rosolowski panels of the Tuscaloosa dossier give a place their
   source does not name either. This version leaves them as they are.

## Responses

The five addresses were requested on December 26, 2026 at 23:25 UTC. Three
responses have the SHA-256 the sort of December 25 lists. The city page has the
same size and another digest, and the EPA profile is 1,698 bytes longer. Every
quotation above was compared with the text of these responses.

| Address | Status | Bytes | SHA-256 |
| --- | --- | --- | --- |
| <https://www.weather.gov/media/ddc/2017%20Spring%20Final.pdf> | 200 | 2,805,700 | `90c23914df0a25aa22bc717387c4329c675a3597cff684acaf21bf4caec49bdb` |
| <https://www.weather.gov/media/directives/010_pdfs_archived/pd01005011a.pdf> | 200 | 205,427 | `5ff78bf167bbd26ec7c4adfac6212a6c2894b4885aa292d7cde6d4ab7a39a112` |
| <https://www.greensburgks.org/1258/2007-EF5-Tornado> | 200 | 84,774 | `3e25aec20a4dd2c817aa50144add0cd328697e79160f96662043b7b5d5a3a820` |
| <https://response.epa.gov/site/site_profile.aspx?site_id=2948> | 200 | 73,421 | `4cc0c1740ac07a3e33469e736e0b92a2006b9c210c1fbf434c861a70d85dc97a` |
| <https://www.weather.gov/ddc/greensburgfiveyear> | 200 | 50,299 | `e7def09d2734c302545d7a0f78e4d2b41c6551fa7e513c993f6e657b50babe29` |
