# Bridge Creek and Moore, May 3, 1999: the reference lines for A9

This record lists the Census Bureau files that hold the county lines, place
limits, roads and base boundary named in Table 2 of Speheger, Doswell and
Stumpf (2002) for A9, the terms the Census Bureau states for them, and what
this repository keeps of them. The replay build places the printed times on
the NWS damage outline with these lines, as
[the note on survey time anchors](../docs/bridge-creek-moore-survey-anchors.md)
describes. This record places nothing and publishes nothing in the museum.

The seven data files were fetched on December 23, 2026 UTC. The two documents
that state the terms were read on December 24, 2026 UTC.

## The files

Every address below starts with
`https://www2.census.gov/geo/tiger/TIGER2010/`.

| File | Bytes | SHA-256 |
| --- | --- | --- |
| `COUNTY/2000/tl_2010_40_county00.zip` | 1,568,642 | `0f04f4e08f24cf555a8a9a435d3847e804533f6c7c3e2cf1e5a2f141b65a4c36` |
| `PLACE/2000/tl_2010_40_place00.zip` | 2,258,070 | `28d0f6e8c0347d61a509b3fbc8ff6d023ddcbf408479d4fe4cccb536f9829d31` |
| `PLACE/2010/tl_2010_40_place10.zip` | 2,534,211 | `ebb0f568f2537df4632b51196b1f883efb93fcb3d8d0fd7c5b8e9ef2c722c691` |
| `ROADS/tl_2010_40087_roads.zip` | 518,743 | `1c67ee2860e001c3596d0c2fd18b6194764dde418f76f8b804b339d113224d9d` |
| `ROADS/tl_2010_40027_roads.zip` | 1,802,334 | `28a35614282d1102c6abab7f9323258b4cd1f8f88adb73dfcda30628df721fdd` |
| `ROADS/tl_2010_40109_roads.zip` | 4,200,312 | `3a6ac54fe0751560ff5988561f9cdd69e5f1694109b094ebc8342708940f675e` |
| `MIL/tl_2010_us_mil.zip` | 2,798,307 | `f7d0c4da43145e667c00f7367dba7177c62307e51c6532894d86adc5ea86e5f6` |

Together they hold 15,680,619 bytes. They are not kept in the repository.

## The terms

The Census Bureau pages that list these files state no license. Two documents
state the terms. The first is the
[2010 TIGER/Line Shapefiles Technical Documentation](https://www2.census.gov/geo/pdfs/maps-data/data/tiger/tgrshp2010/TGRSHP10SF1.pdf)
(200, 4,889,610 bytes, SHA-256
`5b8f9e3cbd9e0403c12b381bd53115c169baeacceba5838d1fadb8e2e5c34c88`).

| The documentation says | Where |
| --- | --- |
| "The TIGER/Line Shapefiles are offered to the public free of charge through the Census Bureau's website." | Section 1.5, page 1-2 |
| "No warranty, expressed or implied, is made with regard to the accuracy of the data in the TIGER/Line Shapefiles, and no liability is assumed by the United States Government in general, or the Census Bureau specifically, as to the positional or attribute accuracy of the data." | Section 1.4, page 1-2 |
| "The boundary information in the TIGER/Line Shapefiles is for statistical data collection and tabulation purposes only. Their depiction and designation for statistical purposes does not constitute a determination of jurisdictional authority or rights of ownership or entitlement and they are not legal land descriptions." | Section 1.4, page 1-2 |
| The names TIGER and TIGER/Line "are registered trademarks of the Census Bureau". They "cannot be used as or within the proprietary product names of any commercial product including or otherwise relevant to Census Bureau data, and may only be used to refer to the nature of such product." | Section 1.4, page 1-2 |
| "The Census Bureau requests that any repackaging of the TIGER/Line Shapefile data, documentation, and other files accompanying it for distribution include a conspicuously placed statement to this effect on the product's cover, the first page of the website, or elsewhere of comparable visibility." | Section 1.4, page 1-2 |
| The suggested citation for the files is "2010 TIGER/Line Shapefiles [machine-readable data files]/ prepared by the U.S. Census Bureau, 2012". | Front matter |

The second is the
[open data page](https://www.census.gov/about/policies/open-gov.html) of the
Census Bureau (200, 324,694 bytes, SHA-256
`fba8a88132b73a98b8e812260a0fe53094af69722ac68d3ffae5020013c0ba6a`, last
revised on July 8, 2026). It says: "The U.S. Census Bureau publishes its data
as open data, meaning it is freely available for use and re-use by the
public."

Neither document names a license by title. This record reads them as allowing
the use made here, with the trademark statement the Census Bureau asks for
and the citation it suggests. That reading is the project's own.

## What the lines are worth

The documentation limits what a position taken from these files can claim.

| The documentation says | Where |
| --- | --- |
| "Coordinates in the TIGER/Line Shapefiles have six decimal places, but the positional accuracy of these coordinates may not be as great as the six decimal places suggest." | Section 2.8, page 2-6 |
| Where the Census Bureau has not realigned the street features, the data "meets, at best, the established National Map Accuracy standards", which the documentation gives as about 50 meters or 167 feet, "where 1:100,000-scale maps from the USGS were the source." | Section 2.8, page 2-6 |
| "The MTAIP modified the base coordinates of virtually all the features in the database, thus the representation of Census 2000 geography will not match the representation depicted in the Census 2000 TIGER/Line files. The inventory and attributes of the 2000 census geography is, however, unchanged." | Section 3.1.2, page 3-7 |

The 2010 edition therefore gives the limits and county lines of the 2000
Census as redrawn after 2000. They are the nearest public record to the lines
of May 1999 that this project found, and they are not the lines of May 1999.
Bridge Creek has no entry in the place file of the 2000 Census, so its limit
comes from the place file of the 2010 Census. The military installation file
is the 2010 edition's only one.

The Bridge Creek town of the 2010 file is not a filled area. Its record has
five rings. The outer ring bounds 57.94 square km, and the four rings inside
it bound 53.71 square km that the town leaves out. What is left is a strip of
4.23 square km, which agrees with the 4,235,737 square m of land the record
states. The build uses the outer ring alone for row 2 and says so in the
row's reference.

## What the repository keeps

The repository keeps the NWS file whole, as
`exhibits/bridge-creek-moore-1999/19990503_overview_filled.kml`, with the
153,447 bytes and the SHA-256 the note lists. NWS pages state that their
information is in the public domain unless noted otherwise, as the
[intake record](bridge-creek-moore-intake-2026-12-04.md) quotes.

Of the Census files it keeps an extract,
`exhibits/bridge-creek-moore-1999/reference-lines.json`, of 255,052 bytes
with SHA-256
`9f8473faa18e42cc87d6fd38c786b61f53a0d4f053960e3d284827db88644e4d`. The
extract holds 18 features and 9,073 coordinate pairs, each exactly as its
file gives it. Its `statement` member carries the trademark statement the
Census Bureau asks for and the citation it suggests, and
[the attribution file](../THIRD_PARTY.md) repeats both. Each file entry gives
the address, the size and the SHA-256 of the file it was cut from. Each
feature keeps the name its file gives it, a county and a place keep their
stated land and water area, and a road keeps the identifiers of the records
its lines came from.

| File | Features kept | What is kept of each |
| --- | --- | --- |
| Counties of the 2000 Census | Grady, McClain, Cleveland and Oklahoma County | The runs of the first ring within 3 km of the box around the outline |
| Places of the 2000 Census | Amber, Moore and Del City | Every ring |
| Places of the 2010 Census | Bridge Creek | Every ring |
| McClain County roads | Interstate 44, State Highway 76 and State Highway 37 | Every line with a vertex within 3 km of the box around the outline |
| Cleveland County roads | Interstate 35, Shields Boulevard and Eastern Avenue | The same |
| Oklahoma County roads | SE 29th Street, Sooner Road and SE 44th Street | The same |
| Military installations | Tinker AFB | Every ring |

`python -m atlas.bridge_creek_moore --census <directory>` cuts the extract
again from the seven files. `tests/test_bridge_creek_moore.py` checks the
extract against the files and their digests when `ATLAS_CENSUS_FILES` names
the directory that holds them, and skips that one check where the files are
absent. Every other check of the build reads the extract alone.

The replay bundle carries none of this geometry. It carries the positions
the build computes from it, each labeled an estimate.
