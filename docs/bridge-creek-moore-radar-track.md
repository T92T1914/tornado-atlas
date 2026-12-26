# Bridge Creek and Moore 1999: a radar track from KTLX Level II

This note defines how the replay of the tornado the NWS labels A9, of May 3
and 4, 1999 UTC, gains a radar track. KTLX is the NWS radar at Twin Lakes,
near Oklahoma City, and Level II is its archived base data. The track places
the middle of the circulation the radar shows on the lowest sweep of each
archived volume where a stated method can place it, and records each place
with the time of the sweep, the height of the beam and the size of the beam
there. The note was written before any code of the track. Of that code the
repository now holds the reader of the volumes, `atlas/level2.py`, the
placement of a sweep, `atlas/radar_couplet.py`, and an extract of the volumes
with the module that runs the method on every sweep of it,
`atlas/radar_track.py`.
[A record](../research/bridge-creek-moore-radar-track-2026-12-26.md) lists
what the build computes from the extract. The package of the event carries
the radar points and the member `radar_track` in replay manifest version 4,
and both validators check them.
[The replay](https://t92t1914.github.io/tornado-atlas/reconstruction.html?event=bridge-creek-moore-1999)
draws the 11 points whose sweeps lie inside its clock and lists all 12, and
[the page of the event](https://t92t1914.github.io/tornado-atlas/bridge-creek-moore.html#radar-volumes)
lists every volume with its result.

A radar point is not a position of the tornado. It is the place of a velocity
signature in one sweep of one radar, 146 to 676 m above the antenna in the
trial below, in a beam 280 to 999 m from top to bottom and 368 to 1,314 m
from side to side. Burgess, Magsig, Wurman, Dowell and Richardson (2002) call
that signature a tornado cyclone signature and write on page 468 that "The
WSR-88D signature is really a sum of the tornado and the larger circulation."
The roadmap calls the result a radar track of the parent circulation. The
replay keeps its marker on the survey anchors of
[the note on survey time anchors](bridge-creek-moore-survey-anchors.md). The
radar points stand beside it, each with its height. None of it is a
reconstruction, and no funnel, width or wind is taken from the radar.

The survey times are not independent of radar. Both papers behind the
anchors say that radar data helped to set their times, as the anchors note
quotes. Speheger and colleagues name KTLX on page 363 among the radars whose
data were "used to reconcile available information regarding times and
locations of the events." Burgess and colleagues analyzed the Level II data
of KTLX and of KCRI, a second radar at Norman. The KTLX volumes are public,
and the track shows what a stated rule finds in them.

Every number of the trial in this note comes from runs made on December 26,
2026 UTC, outside the repository, from the files listed below. The build
repeats the runs under test, and this note is brought up to date if a number
moves. A time that a paper prints is written here as printed, in four digits.
A time of the trial is written with its seconds.

## Sources

| Source | Use here | Copy |
| --- | --- | --- |
| NOAA NEXRAD Level II archive, bucket `unidata-nexrad-level2`, listings of the prefixes `1999/05/03/KTLX/` and `1999/05/04/KTLX/` | Which volumes exist | 50,836 bytes, SHA-256 `a8c7d8ff753b6f85e581a4518a9313b892b9d168a90d6752910f131771be5c08`, 156 keys, and 93,488 bytes, SHA-256 `99a0d74978dff5b994778c0f793367ba1715a43570b2444f55a8e51e00abc9b1`, 287 keys, both fetched at 02:38 UTC on December 26, 2026 |
| The same bucket, 20 volumes from `KTLX19990503_231633.gz` to `KTLX19990504_005204.gz` | The sweeps | The table below. All 20 were fetched at 02:38 UTC on December 26, 2026 |
| The same bucket, `2025/05/03/KTLX/KTLX20250503_000305_V06` | The position of the radar, which the 1999 files do not carry | 3,292,133 bytes, SHA-256 `a41f5f7a9a7b32048184a0321e8fc87c52894367fde687d6760a9017e62782e5`, fetched at 02:45 UTC on December 26, 2026 |
| Radar Operations Center, [Interface Control Document for the RDA/RPG](https://www.roc.noaa.gov/public-documents/icds/2620002AA.pdf), document 2620002AA, Build 24.0, August 19, 2025, Table III | The layout of a radial of 1999, Message Type 1 | 1,680,397 bytes, SHA-256 `98b29802f0c598c51a768217e37f007ec231571e098e8c2fa0ac92c6059b1a81`, fetched at 02:50 UTC on December 26, 2026 |
| Radar Operations Center, [Interface Control Document for the Archive II/User](https://www.roc.noaa.gov/public-documents/icds/2620010J.pdf), document 2620010J, Build 23.0, June 25, 2024, section 7.3.3 | The volume header and the 2,432 byte record | 303,745 bytes, SHA-256 `38a383a5b15a496fb02f6c8e3f799aef0b4c65ad0cf3c68e542681841ef1f7fe`, fetched at 02:50 UTC on December 26, 2026 |
| [Registry of Open Data page of the archive](https://registry.opendata.aws/noaa-nexrad/) | The terms | 18,618 bytes, SHA-256 `af0f7e47ae2703ac7d44e1e4591041eb5e9d368960442adfd1abf25d4f2155bc`, fetched at 02:56 UTC on December 26, 2026 |
| NCEI, [Next Generation Weather Radar (NEXRAD)](https://www.ncei.noaa.gov/products/radar/next-generation-weather-radar) | The sign of a radial velocity | 66,209 bytes, SHA-256 `05cd4cddbd2a62d66ddbe84ba0beba11cacdbc152fdb4d79ab430737380b605e`, fetched at 04:28 UTC on December 26, 2026 |
| Burgess and colleagues (2002), sections 2, 3a, 5a and 6, Table 1, Figure 1 and the captions of Figures 14 and 15, and Speheger, Doswell and Stumpf (2002), page 363 | How the signature was defined, what the first paper reports of it and which radars the survey used | As the [anchor record](../research/bridge-creek-moore-anchors-2026-12-15.md) and the [figure record](../research/bridge-creek-moore-figures-2026-12-23.md) give it |
| McCoy and Stumpf, ["Using a GIS to compare the May 3, 1999 Oklahoma City tornado damage path with WSR-88D signatures"](https://studio.m-anage.com/ams/pdfpapers/46797.pdf), paper P11.1 on the conference paper server of the American Meteorological Society | How a center was placed between the two velocity peaks | 563,525 bytes, SHA-256 `71c71ffe00838d0086fc9ddfcd41ac5705a59cc103f5c99ce0cf952fa8b27559`, fetched at 02:47 UTC on December 26, 2026 |
| NWS Norman damage path KML, the outline and the midline of the package | The corridor of the search and the distances along the midline | As the note on survey time anchors gives it |

The file of McCoy and Stumpf prints a paper number and no conference name or
year. Its references run to 2002, and this note dates it 2002 on that ground.
The DOI of Burgess and colleagues, `10.1175/1520-0434(2002)017<0456:ROOTMO>2.0.CO;2`,
resolved through the DOI handle service at 02:52 UTC on December 26, 2026.

The registry page states the terms of the archive in these words: "NOAA data
disseminated through NODD are open to the public and can be used as desired."
It adds that "NOAA requests attribution for the use or dissemination of
unaltered NOAA data. However, it is not permissible to state or imply
endorsement by or affiliation with NOAA." The terms end with this sentence:
"If you modify NOAA data, you may not state or imply that it is original,
unaltered NOAA data."

| Volume | Bytes | SHA-256 | Records | Lowest Doppler sweep, UTC |
| --- | --- | --- | --- | --- |
| `KTLX19990503_231633` | 2,222,162 | `074e165066599367b707fafb17dbcb9a810465e192eb2bae5b3c4890e86df345` | 5,804 | 23:16:53 to 23:17:12 |
| `KTLX19990503_232134` | 2,268,023 | `4352e30cf8ea0dca3e0eb08ea07a43ec44740dee815fe6ff5d6b1da7e8f1ac78` | 5,894 | 23:21:54 to 23:22:13 |
| `KTLX19990503_232635` | 2,183,811 | `94fca01611aa8c795ef5f5fc71e2afb1f155cf159047130c605790766a5a1a31` | 5,856 | 23:26:55 to 23:27:13 |
| `KTLX19990503_233134` | 2,302,666 | `32b6c6aee96bb3f5b9a0c895c097afff69d4ae617570e35ce06bb5f70325e96f` | 5,857 | 23:31:54 to 23:32:12 |
| `KTLX19990503_233631` | 2,344,124 | `6b831047651437688a0fcae206559c0d1ecb1ede21535401647098bc436cebda` | 5,857 | 23:36:51 to 23:37:10 |
| `KTLX19990503_234129` | 2,305,138 | `21b656eaaceb9547bf0cdc4e19b86c132834d1fded90f5838733c086bd7ac51c` | 5,857 | 23:41:49 to 23:42:08 |
| `KTLX19990503_234626` | 2,316,694 | `fbac60def01d5e27fa6dc769327431d4341a039dbb1954a70066955de5441a95` | 5,856 | 23:46:47 to 23:47:05 |
| `KTLX19990503_235123` | 2,267,842 | `c626e6864e3a7584aac0f1ee6f8440fa6512901ecb512e7834a75caf27208b57` | 5,857 | 23:51:43 to 23:52:02 |
| `KTLX19990503_235621` | 2,338,885 | `6b57a925e9f036495a977c9a85ae58833c3608773ec627a3d8b0438af0974715` | 5,857 | 23:56:41 to 23:57:00 |
| `KTLX19990504_000227` | 2,351,265 | `d2cf81debdf8cfbe7d58c3ee0b20b4a6e5d413808f03bc7676949bc398ce73a7` | 5,857 | 00:02:47 to 00:03:06 |
| `KTLX19990504_000725` | 2,287,786 | `4971472e4153d0b4b1d02b8a1bdf4b074e82ec1c7b854bfb67394c28cfec3e13` | 5,571 | 00:07:45 to 00:08:03 |
| `KTLX19990504_001223` | 2,371,858 | `953f7628ea496697d0ea187a3418972591e950387177d95bcb6666b88f566644` | 5,857 | 00:12:43 to 00:13:01 |
| `KTLX19990504_001721` | 2,413,987 | `c470789a8359d5f9faae4f90b7c70105d7e9ad65be338f723594d2662ba8d20d` | 5,857 | 00:17:41 to 00:17:59 |
| `KTLX19990504_002218` | 2,473,255 | `1d94cbb7680e2ba2e888b098631762cc024924d1e04a0ca3465333dab761bf65` | 5,858 | 00:22:38 to 00:22:57 |
| `KTLX19990504_002716` | 2,482,798 | `ef51199aa6057cdcae5f7e9610bb63a29738541248bf0de3ce208dc368e373b6` | 5,857 | 00:27:36 to 00:27:55 |
| `KTLX19990504_003214` | 2,431,508 | `d50aacee3e03b664dd8814a14c1b2aacec8b8d868d81f445080abeaba59e4564` | 5,857 | 00:32:34 to 00:32:52 |
| `KTLX19990504_003711` | 2,364,125 | `a66c9fc97da8342ed3f55acb37e81ab9c4f769b5558bac9cb52b1e6e59ec9964` | 5,857 | 00:37:32 to 00:37:50 |
| `KTLX19990504_004208` | 2,387,663 | `a086cf44909d0343f627f309006daac1c3101249151a511c1573c431c800bc3c` | 5,858 | 00:42:28 to 00:42:47 |
| `KTLX19990504_004706` | 2,458,057 | `7671b8e29c5d8419463b8517e49792889b1a6b79b90c13dc3412cef7d6268348` | 5,857 | 00:47:26 to 00:47:45 |
| `KTLX19990504_005204` | 2,439,471 | `67a97fdd48f11b899e1cd7dca42a9170758b3be0de66ef5daec1a078d43cb944` | 5,857 | 00:52:24 to 00:52:43 |

Each object key is the volume name under its date prefix, such as
`1999/05/03/KTLX/KTLX19990503_231633.gz`. The size of every file equals the
size in the listing, and its MD5 equals the ETag the listing prints. The
sweep times run from the first radial of the sweep to the last one the
method keeps, rounded to the second.

## What the volumes hold

A volume of 1999 is a gzip file. Unpacked, it is a header of 24 bytes and
then records of 2,432 bytes, each a 12 byte channel header, a 16 byte message
header, a message and 4 bytes after it. The message of a radial is 2,400
bytes, and the 4 bytes after it are zero in every record of the 20 volumes.
The header begins with the characters `ARCHIVE2.` and a three digit number,
then a date in days counted from January 1, 1970 as day 1, then the time in
milliseconds of the day. The Archive II document of today lists names of the
form `AR2V00xx` and does not list `ARCHIVE2.`, so the layout of these files
rests on the cross check below as well. The last four bytes of the header,
where later files name the radar, are zero in all 20 volumes. A reader has
to be told that the radar is KTLX.

The volumes hold messages of two types. Type 1 is one radial, with a header
of 100 bytes that Table III of the RDA/RPG document still prints. Type 2 is a
status message, which the track does not read. Every radial names volume
coverage pattern 11, and each of the 20 volumes has 16 sweeps.

The lowest elevation is swept twice. The first sweep holds reflectivity in
460 gates of 1 km. The second holds velocity and spectrum width in 920 gates
of 250 m, and it is the sweep the track reads. The file gives the center of
its first gate as -375 m, so the third gate is the first at a positive range,
at 125 m. The sweep has 367 radials about 1 degree apart, 368 in one volume,
which is a few more than one turn, and it takes 18.8 seconds. The radials
record an elevation of 0.439 or 0.483 degrees, two neighboring steps of the
0.044 degrees in which the file counts angles, and the mean of a sweep is
0.449 to 0.454 degrees. The nominal angle is 0.5 degrees.

Velocity is stored in one byte for each gate, in steps of 0.5 m per second. A
stored 0 means a signal below threshold and a stored 1 means a range folded
gate. The Nyquist velocity of the sweep is 26.10 m per second in 19 of the
volumes and 28.19 in `KTLX19990503_232134`. A radial velocity outside that
range is stored folded, moved by a whole Nyquist interval of 52.20 or 56.38 m
per second. Table 1 of Burgess and colleagues prints a Nyquist velocity of 34
m per second for the WSR-88D. The files give the values above for the lowest
Doppler sweep, and this note does not resolve the difference.

One volume is cut. `KTLX19990504_000725` unpacks to 5,571 whole records and
228 bytes more, where the volume before it and the volume after it hold 5,857
each. Its last whole radial is of 00:12:06.537, in the highest sweep, and its
two lowest sweeps are whole. `KTLX19990503_231633` holds 5,804 records and
`KTLX19990503_232134` holds 5,894.

The archive has gaps before these volumes. The listing holds no KTLX volume
between `KTLX19990503_230052` and `KTLX19990503_231633`, and none between
`KTLX19990503_214412` and `KTLX19990503_221908`. Two files of the hour before
these volumes are short. `KTLX19990503_230052`, the last before the later
gap, holds 68 radials, a part of one sweep. `KTLX19990503_224404` holds 127
radials, also a part of one sweep, and the listing holds a volume of 1.7 MB
after it at 22:45:46. The published start of A9 is 23:26, so the later gap
ends ten minutes before it.

The trial read the volumes with a reader written for it and compared the
reader with MetPy 1.7.1, a library of the Unidata Program Center, on 24
files: the 20 volumes, the whole volume on each side of them and the two
short files. The two readers gave the same count of radials and sweeps, and
the same azimuth, elevation, time and Nyquist velocity for every radial.
Every reflectivity and velocity gate was equal. In `KTLX19990503_235621` that
is 339,597 reflectivity gates and 1,305,119 velocity gates. Spectrum width
was not compared. MetPy refuses `KTLX19990504_000725` as it stands and reads
it once the last 228 bytes are left off.

The reader of the repository, `atlas/level2.py`, was compared in the same way
with MetPy and with the trial reader on the same 24 files, on December 26,
2026 UTC, and spectrum width was compared as well. The 128,697 radials agree
in every field named above. A gate without a value in one reader is without
one in the others, and every value is equal: 7,318,233 of reflectivity,
27,432,866 of velocity and 27,432,866 of spectrum width.

## What the two papers did

Burgess and colleagues analyzed the KTLX data with the WSR-88D Algorithm
Testing and Display System, "which featured an automatic dealiasing
algorithm", and left out velocities from sample volumes with very large
spectrum width (page 457). They found that the usual signature of a tornado,
a strong velocity difference between adjacent azimuths at one range, "does
not apply in the Oklahoma City tornado case", because "the maximum velocity
difference in the tornado vicinity was separated across several azimuths".
Their rule follows on page 461: "By taking the maximum velocity difference
across a horizontal distance of less than 1.85 km, a small-scale couplet was
identified and will be referred to as a tornado cyclone signature (TCS)." The
same page says that the signature at low elevation angles "corresponded
relatively well to tornado location". Figure 1 of the paper marks the time
and the velocity difference of that signature at fifteen places along the
damage track, and the figure record reads those marks from the image.

McCoy and Stumpf worked on the 0.5 degree velocity data of the same radar for
15 volume scans. Their section 2 gives the period as 2331 UTC to 0042 UTC.
They write that "Some of the radial velocity data had to be manually
dealiased to remove velocity ambiguities." For each scan "the maximum inbound
and outbound velocities of the 0.5° vortex signatures were obtained manually
from the radar data, but using the NSSL Mesocyclone Detection Algorithm
(Stumpf et al. 1998) as guidance." They then "drew a circle centered halfway
between the maximum inbound and outbound velocities with a diameter equal to
the distance between the centers of these two velocities."

Neither paper prints the positions as coordinates. McCoy and Stumpf picked
the two peaks by hand, and Burgess and colleagues do not say how the couplet
was picked. The track takes one rule from each. The pair of gates is the
largest velocity difference inside 1.85 km, and the center is halfway between
the two gates. Everything else in the method below is a rule of this note,
because a build needs rules it can repeat.

## The method

1. The volumes. The track reads every volume from the first after the later
   gap of the archive to the first that begins after the published end of
   00:48. That is the 20 volumes of the table above.
2. The sweep. In each volume the track reads the first sweep that holds
   velocity. The radials are taken in the order recorded, and those recorded
   after the antenna is back within half a degree of its first azimuth are
   left out, two or three in each volume. The radials kept are then put in
   order of azimuth, counted from the direction opposite the mean bearing of
   the vertices of the outline, so that north never splits the corridor. The
   first radial and the last one kept are neighbors in azimuth and about 18.6
   seconds apart. The record gives the azimuth of that seam for every sweep.
   Two radials next to each other in that order are read as neighbors in
   space, whatever the angle between them, so a radial missing between them
   would go unseen. The cutter of the extract therefore refuses a sweep in
   which two radials recorded one after the other are 1.6 degrees or more
   apart, and the cutter and the reader refuse a box in which two neighbors
   are that far apart. In the 20 sweeps the largest step between two radials
   recorded one after the other is 1.10 degrees. The least that two steps in
   a row add up to, which is the least a single missing radial could leave,
   is 1.80 degrees. Three of the boxes hold the seam of their sweep, and the
   widest of the three seams is 1.41 degrees. A seam can be wider than
   another step by up to half a degree, because the radials within half a
   degree of the first azimuth were left out. The limit of 1.6 degrees was
   chosen on these volumes, above every seam their steps allow and below the
   least a missing radial could leave. A radial missing beside a seam can
   leave a seam below 1.6 degrees, which the angle alone does not show. The
   cutter finds it in the order recorded, where the radials left out follow
   the last one kept. The cutter and the reader refuse a box that holds the
   seam of a sweep with no radial left out. The reader has the box alone and
   cannot see a radial the volume lacked. It refuses a box whose seam does
   not lie between the two radials whose times the extract gives as the end
   and the start of the sweep.
3. The place of a gate. The slant range of a gate is the range of its center
   as the file gives it. Its height above the antenna and its distance over
   the ground follow the model of an Earth of four thirds its radius, with a
   radius of 6,371,000 m and the mean elevation of the radials kept. For a
   slant range r, an elevation e and R equal to four thirds of the radius,
   the height h is the square root of r² + R² + 2rR sin e, less R. The ground
   distance is R times the arc sine of a quotient, r cos e over the sum of R
   and h. The gate is then placed on the WGS84 ellipsoid at that distance
   from the radar along the azimuth of the radial, and laid on the local
   plane of the anchors note. The distances of steps 5 and 8 are taken on
   that plane, and the distance of step 13 on the ellipsoid. The two differ
   by about 0.2 percent at the ends of the path.
4. The radar. KTLX stands at 35.33336 N, 97.27776 W. The volume block of the
   2025 file gives that position, a site 370 m above sea level and a feedhorn
   19 m above the ground. The file stores 35.3333625793457 and
   -97.27776336669922 in single precision, and the method takes them to five
   decimals. The method assumes the antenna stood there in 1999.
5. The corridor. A gate is a candidate when its place is inside the
   published damage outline or within 3,000 m of it. The corridor is the same
   for every sweep and uses no time.
6. Unfolding. The stored velocities are unfolded in a box of radials and
   gates around the corridor, three radials and twelve gates wider on each
   side. A gate is valid when its stored byte is above 1. Every two valid
   gates next to each other in range or in azimuth form an edge. The cost of
   an edge is the size of the difference of its two stored values once whole
   Nyquist intervals are taken out of it. Edges are taken from the cheapest
   up. Between equal costs the edge whose first gate comes first is taken, by
   radial and then by range, and then the one whose second gate comes first.
   An edge between two groups of gates joins them, and the smaller group
   moves by the whole intervals that bring the two gates of the edge within
   the Nyquist velocity of each other. A difference exactly halfway between
   two counts of intervals takes the even count. Stored values lie in steps
   of 0.5 m per second over a span of 126.5 m per second at most. With
   Nyquist velocities of 26.10 and 28.19 m per second, no two gates of these
   volumes can differ so. Of two groups of one size, the group
   of the second gate moves. An edge inside one group changes nothing. When
   every edge is taken, each group is moved as a whole so that the count of
   intervals most common among its gates is zero, and the lower count when
   two are equally common. Gates that no chain of valid neighbors joins stay
   in groups of their own. This note calls the whole step the tree.
7. Mending. A break is a pair of neighboring gates, diagonals included, that
   differ by more than the Nyquist velocity after unfolding. In each pass the
   gates that have a break when the pass begins are visited in order of
   radial and then range. A gate moves by one interval when the move leaves
   it with fewer breaks than it has. Of the two directions the one with fewer
   breaks is taken, and down when they are equal. The passes repeat until no
   gate moves. Each move lowers the count of breaks in the box by at least
   one, so they end, and the build stops them at 200 in any case. The trial
   needed three at most.
8. The pair. Among the candidate gates of one group, the pair is the two
   gates on different radials, less than 1,850 m apart, with the greater
   velocity at the greater azimuth, whose velocity difference is largest.
   NCEI describes base velocity as the radial component of the wind "either
   toward the radar (negative values) or away from the radar (positive
   values)", so that order of the two gates is the sense of a cyclonic
   circulation seen from above. Between equal differences the pair whose
   gate of lower azimuth comes first is taken, by radial and then by range,
   and then the one whose other gate comes first.
9. The center. The center of the sweep is halfway between the two gates on
   the local plane.
10. The time. The time of the center is halfway between the times of its two
    radials, which the file records to the millisecond.
11. The height and the beam. The height is that of the beam center at the
    mean slant range of the two gates, by the model of step 3, with the mean
    of the elevations the two radials record. A radial records 0.439 or 0.483
    degrees, so two centers at nearly one range can differ by about 20 m in
    height. Table 1 of Burgess and colleagues gives 0.95 degrees as the
    stationary beamwidth of the WSR-88D and 1.25 degrees as its effective
    beamwidth while it turns. The beam is taken as the slant range times 0.95
    degrees in radians from top to bottom, and as the slant range times 1.25
    degrees from side to side. The record carries both.
12. The floor. A sweep whose largest difference is below 40 m per second is
    recorded as not placed, with its pair. A sweep with no pair at all is
    not placed either. A difference of 40 or more is above the floor.
    Burgess and colleagues write on page 461 that "values
    were already somewhat large before tornado formation", which they give
    as greater than 40 m per second, and on page 463 that values greater
    than 45 "formed through a deep column as the tornado formed". The floor
    is the lower of the two. Both sentences read a section of time against
    height, and neither is about the lowest sweep alone.
13. The doubt. Every sweep above the floor is placed three more times, each
    time with one rule changed. The first variant also joins gates across
    the diagonals in step 6. The second leaves out the mending of step 7.
    The third takes a pair limit of 1,400 m in step 8. A sweep is recorded
    as in doubt when a variant puts the center more than 1,000 m from the
    center of the method, or takes the pair below the floor. A variant that
    finds no pair counts as one below the floor. Every other sweep above the
    floor is recorded as placed. The 1,000 m is the height of
    the beam from top to bottom at the far end of the path.

A sweep therefore ends as placed, in doubt or not placed. Only a placed sweep
gives a radar point.

Unfolding from the most alike neighbors outward is a rule of continuity. An
automated scheme for Doppler velocities that rests on continuity between
neighboring gates is described by Zhang and Wang (2006),
[DOI 10.1175/JTECH1910.1](https://doi.org/10.1175/JTECH1910.1), whose
abstract was read for this note. The rule here is simpler than theirs and is
not their scheme. The four thirds model is the usual one. Davies-Jones, Wood
and Askelson (2019), [DOI 10.1175/MWR-D-18-0356.1](https://doi.org/10.1175/MWR-D-18-0356.1),
write in their abstract that "Standard practice assumes a hypothetical
equivalent magnified earth" and that its formula for height agrees with their
exact one "to within 1 m". Both DOIs resolved through the handle service at
03:14 UTC on December 26, 2026.

## What the trial found

The trial ran the method on the 20 volumes. The first table gives the pair of
every sweep. Range is the distance over the ground from the radar to the
center. The farthest variant is the largest distance from the center of the
method to the center under one of the three variants of step 13.

| Volume | Time, UTC | Azimuth, degrees | Range, km | Beam center above the antenna, m | Beam, top to bottom, m | Beam, side to side, m | Gates apart, m | Velocity difference, m per second | Farthest variant, m | Result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `19990503_231633` | 23:16:56 | 289.7 | 16.86 | 146 | 280 | 368 | 1,760 | 35.2 |  | not placed |
| `19990503_232134` | 23:22:07 | 247.4 | 60.24 | 676 | 999 | 1,314 | 1,263 | 46.5 | 0 | placed |
| `19990503_232635` | 23:27:01 | 248.0 | 58.87 | 656 | 976 | 1,284 | 1,038 | 41.7 | 49,664 | in doubt |
| `19990503_233134` | 23:31:55 | 250.1 | 54.62 | 595 | 906 | 1,192 | 963 | 86.4 | 1,772 | in doubt |
| `19990503_233631` | 23:37:08 | 252.3 | 49.99 | 531 | 829 | 1,091 | 880 | 88.7 | 442 | placed |
| `19990503_234129` | 23:42:02 | 253.2 | 46.74 | 487 | 775 | 1,020 | 1,779 | 67.2 | 930 | placed |
| `19990503_234626` | 23:46:56 | 252.6 | 43.74 | 448 | 725 | 954 | 779 | 78.9 | 463 | placed |
| `19990503_235123` | 23:51:50 | 254.2 | 40.87 | 412 | 678 | 892 | 658 | 87.9 | 512 | placed |
| `19990503_235621` | 23:56:44 | 256.8 | 38.74 | 386 | 642 | 845 | 1,302 | 70.7 | 125 | placed |
| `19990504_000227` | 00:02:56 | 257.1 | 35.24 | 343 | 584 | 769 | 1,828 | 52.7 | 1,513 | in doubt |
| `19990504_000725` | 00:07:51 | 260.4 | 28.87 | 271 | 479 | 630 | 1,800 | 49.7 | 792, and below the floor | in doubt |
| `19990504_001223` | 00:12:45 | 262.2 | 27.86 | 281 | 462 | 608 | 1,411 | 55.2 | 246 | placed |
| `19990504_001721` | 00:17:58 | 267.5 | 26.12 | 241 | 433 | 570 | 882 | 81.9 | 230 | placed |
| `19990504_002218` | 00:22:52 | 273.5 | 22.75 | 205 | 377 | 496 | 473 | 88.9 | 0 | placed |
| `19990504_002716` | 00:27:46 | 278.6 | 19.87 | 176 | 330 | 434 | 351 | 88.9 | 335 | placed |
| `19990504_003214` | 00:32:41 | 294.4 | 16.50 | 143 | 274 | 360 | 1,846 | 56.7 | 1,499 | in doubt |
| `19990504_003711` | 00:37:35 | 300.0 | 16.87 | 146 | 280 | 368 | 272 | 92.9 | 149 | placed |
| `19990504_004208` | 00:42:29 | 311.7 | 17.62 | 167 | 292 | 385 | 609 | 68.4 | 149 | placed |
| `19990504_004706` | 00:47:41 | 297.0 | 13.97 | 119 | 232 | 305 | 1,703 | 30.5 |  | not placed |
| `19990504_005204` | 00:52:35 | 285.5 | 17.11 | 149 | 284 | 374 | 1,789 | 32.2 |  | not placed |

Seventeen sweeps have a pair above the floor. Twelve of them are placed and
five are in doubt. Three sweeps are not placed. The sweep of 23:16:56 is ten
minutes before the published start. The sweeps of 00:47:41 and 00:52:35 come
at and after the published end of 00:48.

The build computed this table again from the 20 volumes on December 26, 2026
UTC. Five cells changed by one in the last digit, because the trial had
rounded each of those values once for its record and once more for the
table. They are the heights at 00:02:56, 00:07:51 and 00:17:58, the azimuth
at 00:22:52 and the beam from side to side at 00:42:29. No pair and no
result changed.

The second table sets the 17 centers against the package. The marker is that
of the replay at the same second. The mark is the one Figure 1 of Burgess and
colleagues draws for that sweep, as the figure record reads it, and the
fifteen marks are matched in order to the fifteen sweeps from 23:31:55 to
00:42:29. A mark is a time the paper placed along the damage track. The paper
says the times "were calculated from known damage times and radar positions
of tornado signatures" (page 457), so a mark is not a radar position alone.

| Time, UTC | Result | Along the midline, km | From the midline, m | Marker at that second, km | Radar less marker, km | Mark of Figure 1, km | Radar less mark, km |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 23:22:07 | placed | 0.12 | 686, outside |  |  |  |  |
| 23:27:01 | in doubt | 1.61 | 189, inside | 1.68 | -0.07 |  |  |
| 23:31:55 | in doubt | 6.31 | 282, inside | 5.94 | +0.38 | 4.53 | +1.78 |
| 23:37:08 | placed | 11.22 | 850, outside | 9.43 | +1.79 | 9.57 | +1.65 |
| 23:42:02 | placed | 14.54 | 975, outside | 12.71 | +1.83 | 13.95 | +0.59 |
| 23:46:56 | placed | 17.35 | 202, inside | 15.99 | +1.37 | 17.14 | +0.21 |
| 23:51:50 | placed | 20.45 | 48, inside | 19.27 | +1.18 | 19.95 | +0.50 |
| 23:56:44 | placed | 23.06 | 904, outside | 22.55 | +0.52 | 22.58 | +0.48 |
| 00:02:56 | in doubt | 26.35 | 407, inside | 27.15 | -0.80 | 27.05 | -0.70 |
| 00:07:51 | in doubt | 33.12 | 88, inside | 32.46 | +0.66 | 30.85 | +2.27 |
| 00:12:45 | placed | 34.46 | 70, inside | 35.44 | -0.99 | 34.36 | +0.10 |
| 00:17:58 | placed | 37.58 | 126, inside | 39.35 | -1.77 | 38.00 | -0.42 |
| 00:22:52 | placed | 41.82 | 159, inside | 42.82 | -1.00 | 41.47 | +0.35 |
| 00:27:46 | placed | 45.27 | 16, inside | 45.90 | -0.63 | 44.66 | +0.61 |
| 00:32:41 | in doubt | 51.27 | 401, outside | 50.48 | +0.80 | 48.66 | +2.61 |
| 00:37:35 | placed | 52.86 | 179, inside | 54.10 | -1.24 | 53.29 | -0.43 |
| 00:42:29 | placed | 56.52 | 92, inside | 56.85 | -0.33 | 56.90 | -0.38 |

Eight of the twelve placed points lie inside the published outline. The
farthest from the midline is 975 m from it, at 23:42:02. The point of
23:22:07 comes before the clock of the replay starts. It lies 0.12 km along
the midline and 686 m to one side of it, four minutes before the published
start.

The build computed the second table again from the extract on December 26,
2026 UTC. Six cells changed by one in the last digit. Five are distances
from the midline, at 23:31:55, 23:42:02, 00:22:52, 00:37:35 and 00:42:29. The
trial had placed the radar at the two values the 2025 file stores, and the
build places it at the five decimals of step 4, which is 0.42 m away. The
sixth is the marker at 00:17:58, which the trial had rounded twice.
[The record](../research/bridge-creek-moore-radar-track-2026-12-26.md) lists
the six with both values. No pair, no time and no result changed.

Eleven placed points lie inside the clock. They run from 1.77 km behind the
marker to 1.83 km ahead of it. The five before 00:00 are all ahead of the
marker, by 0.52 to 1.83 km. The six after 00:00 are all behind it, by 0.33 to
1.77 km.

Eleven placed points have a mark of Figure 1. Ten of them lie within 0.61 km
of their marks along the midline. The point of 23:37:08 lies 1.65 km beyond
its mark, with a pair of 88.7 m per second whose gates are 880 m apart, and
no variant moves it by more than 442 m. The figure record puts the doubt of
its own reading at 253 m for the eye and at up to 1,125 m for the scale of
the figure.

The five sweeps in doubt are these.

1. At 23:27:01 the pair is the weakest above the floor, 41.7 m per second.
   Without the mending a lone gate stays a whole interval off, and the
   variant takes a pair of 54.2 m per second 51 km along the midline.
2. At 23:31:55 the pair is 86.4 m per second across 963 m. With the
   diagonals joined the pair is 59.2 and its center lies 1,772 m away. The
   center of the method lies 1.78 km beyond the mark of Figure 1.
3. At 00:02:56 the two gates are 1,828 m apart. Without the mending the
   center lies 1,513 m away.
4. At 00:07:51 the pair of 49.7 m per second lies at a boundary in the stored
   velocities. On the radial of 260.4 degrees the stored value is 22.0 m per
   second at 27.9 km and -12.0 at 28.1 km. That is a change of 34.0, or of
   18.2 the other way if one of the two gates is folded, and continuity
   cannot say which. The gates of the pair are 1,800 m apart, and with the
   pair limit of 1,400 m the largest pair is 39.2, below the floor. The
   center lies 2.27 km beyond the mark of Figure 1. With no unfolding at all,
   the largest pair of that sweep falls 0.24 km short of the mark along the
   midline and 1,043 m from the midline.
5. At 00:32:41 the two gates are 1,846 m apart. With the pair limit of 1,400
   m the center lies 1,499 m away, and with the diagonals joined 1,444 m,
   which the trial had as 1,443. The center of the method lies 2.61 km beyond
   the mark of Figure 1.

Three of the four centers that lie more than 1 km from their marks are among
the sweeps in doubt. The doubt rule does not read the marks. Cost 8 below
says how its variants were chosen.

Four ranges that Burgess and colleagues state can be set against the trial,
all on placed sweeps. The caption of Figure 15 gives the range from KTLX to
the tornado as 28.0 km at 0012 and 20.0 km at 0028. The trial gives 27.86 km
at 00:12:45 and 19.87 km at 00:27:46. Page 467 gives 22 km at 0022 and 16 km
by 0038, and the trial gives 22.75 km at 00:22:52 and 16.87 km at 00:37:35.

The velocity differences of the trial run higher than the published ones.
Page 467 puts the largest of the whole event, 85 m per second, at 0038. The
trial has its largest, 92.9, on the sweep of 00:37:35, and five more sweeps
above 85: 86.4, 88.7, 87.9, 88.9 and 88.9. Page 461 gives values near 70 m
per second for 2345 to 2350 and near 2355. The trial has 78.9 at 23:46:56,
87.9 at 23:51:50 and 70.7 at 23:56:44.

On six of the twelve placed sweeps the two gates of the pair are neighbors,
on radials next to each other and at the same range or one gate apart. On
five of the six the stored values of the two gates differ by 11.5 to 25.5 m
per second, and the unfolding reads them two whole intervals further apart,
because each gate follows the field on its own side. At 00:37:35 the stored
values are 7.5 and -4.0, and they are read as -44.7 and 48.2. Such a pair is
itself a break as step 7 defines one, and the mending leaves it, because no
move of either gate lowers its count of breaks. The data cannot show that
reading to be right. Over the 20 sweeps the mending moved 0 to 12 gates in a
sweep, and 7 to 89 breaks stay in the box after it.

The seam of step 2 falls inside the box on three placed sweeps, at 279.9
degrees at 23:37:08, at 304.5 degrees at 00:17:58 and at 292.8 degrees at
00:42:29. There the tree and the mending join radials recorded about 18.6
seconds apart. No pair of the trial lies across a seam.

An earlier form of the unfolding was tried first and dropped. It spread from
the smoothest gate of the box, taking next the gate that needed the smallest
change to agree with the median of its settled neighbors. At the boundary of
00:07:51 the two forms differ by a whole interval over part of the field, and
the pair of the spreading form there is 62.7 m per second. This note takes
the tree because it joins the most alike gates first. The trial cannot show
which of the two is right.

The velocity difference is far less steady than the place. At 23:42:02 the
method gives 67.2 m per second. The variant with the diagonals gives 59.7,
the variant without the mending 50.2, and the spreading form 92.4 with the
mending and 68.4 without. The centers of those four lie within 930 m of the
center of the method.

Five more runs changed one parameter each. With a corridor of 2,000 m every
sweep above the floor keeps its pair. With 5,000 m, 16 of the 17 keep theirs.
At 23:27:01 a pair of 43.2 m per second, 52 km along the midline and 3.3 km
from it, outranks the pair of 41.7, and the sweep of 00:52:35, after the
tornado ended, passes the floor with a pair of 43.2. With a pair limit of
3,000 m the center moves on seven of the 17 sweeps, by as much as 4.12 km
along the midline at 00:02:56. With a pair limit of 1,000 m the pairs of
23:22:07, 23:27:01 and 00:07:51 fall below the floor. With no unfolding the
difference of a pair cannot pass one Nyquist interval, and it is 47.0 to 53.0
m per second on 19 of the 20 sweeps.

Two volumes outside the 20 were read as a test of the floor. The sweep of
`KTLX19990504_005702`, at 00:57, gives 35.0 m per second and is not placed.
The sweep of `KTLX19990503_225552`, at 22:56, gives a pair of 45.7 m per
second 53 km along the midline, half an hour before the tornado began at the
other end of it. Two of the three variants take that pair below the floor, so
the sweep is in doubt and gives no point. The floor alone would have placed
it.

## What the placement costs

1. In height. A radar point is a place in a beam and not a place on the
   ground. The beam center is 146 to 676 m above the antenna at the placed
   points, and the antenna is 389 m above sea level. No source of the package
   gives the height of the ground along the path, so the track states heights
   above the antenna and none above the ground. A circulation that leans with
   height stands somewhere else at the ground. Burgess and colleagues give
   beam center heights of 300 m to 1 km above the ground for the two WSR-88D
   radars on page 457, and of 100 to 300 m above the radar for the times
   0012, 0024 and 0027 in the caption of Figure 14. The trial gives 176 to
   281 m above the antenna for the sweeps of 00:12:45 to 00:27:46. This note
   does not resolve the difference from the heights of page 457. The four
   thirds model stands for average refraction, and the refraction of that
   evening is not known.
2. In width. The beam is 280 to 999 m from top to bottom at the placed
   points and 368 to 1,314 m from side to side. Gates are 250 m long and
   radials about 1 degree apart, which is about 1,050 m at 60 km and about
   300 m at 17 km. A center halfway between two gate centers cannot be known
   closer than half of those steps.
3. In time. The two gates of a pair were recorded within 0.16 seconds of each
   other on every sweep above the floor. The centers of two sweeps in a row
   are 293 to 372 seconds apart in time, and nothing is known of the
   circulation between them. The scene therefore joins no two radar points.
4. In the unfolding. The placed pairs differ by 46.5 to 92.9 m per second
   against a Nyquist velocity of 26.10 or 28.19, and on 11 of the 12 placed
   sweeps a gate of the pair was moved by a whole interval. Where two
   neighboring gates stand on the two sides of a tight circulation, no rule
   of continuity can tell how many intervals lie between them, and six
   placed pairs are of that kind. Five of 17 sweeps are in doubt for that
   reason or for the pair limit, and on a placed sweep a variant still moves
   the center by up to 930 m. The velocity difference moves far more and
   runs higher than the published values, so the scene shows none, and the
   record carries it as a property of the pair under this rule and never as
   a wind of the tornado.
5. In the corridor. The rule searches near the published outline alone. It
   cannot find a circulation that stood elsewhere, and a radar point can
   never lie far from the damage path. That part of the agreement between
   the track and the path is made by the rule. Outside the published times
   the rule can still return a pair.
6. In the pair limit. The 1.85 km comes from one paper, which gives no
   reason for the number. At 3 km seven of the 17 centers move. Three of the
   five sweeps in doubt have gates 1,800 m or more apart.
7. In the floor. The 40 m per second comes from one sentence of one paper.
   The weakest placed pair is 46.5 and the strongest pair not placed is 35.2.
   The sweep of 22:56 shows that a pair above the floor can be false.
8. In the doubt rule. Its three variants, its 1,000 m and its 1,400 m are
   choices of this note, made on the same 20 volumes after the comparison
   with Figure 1 was seen. The trial is therefore no test of the rule. A
   sweep that passes is not shown to be right. The point of 23:37:08 passes
   and lies 1.65 km beyond its mark.
9. Against the papers. Burgess and colleagues used the automatic dealiasing
   of their software and write that "In general, improperly dealiased data
   were not a problem during the analysis." They left out gates of very
   large spectrum width and do not say how the couplet was picked. McCoy and
   Stumpf dealiased some of the data by hand and picked the two peaks by
   hand. The rule does none of that. Where a radar point and a mark of
   Figure 1 lie apart, this note cannot say which is nearer the circulation.
10. Against the anchors. The survey times were set with the help of radar
    data, so a radar point is not an independent check on a pin. The marks of
    Figure 1 rest on radar positions and on known damage times together.
11. In the radar position. It comes from a file of 2025. The four ranges of
    Burgess and colleagues agree with the trial within 0.9 km, and they are
    printed to 1 km or to 0.1 km.
12. In the seam. A sweep starts at a different azimuth in every volume, and
    on three placed sweeps the unfolding joins gates recorded about 18.6
    seconds apart. The build stops when a pair lies across a seam, and this
    note is then revised.
13. In the frame. Gates are placed on the WGS84 ellipsoid. Distances along
    the midline are those of the package, on the local plane of the anchors
    note.

## The new coverage

Replay manifest version 4 carries the fields of version 3 and one more,
`radar_sources`. A version 3 package validates as it does today, and so do
versions 1 and 2. The coverage gains a fifth value.

```json
"coverage": {
  "positions": "survey_time_anchors",
  "between_positions": "outline_midline_constant_speed",
  "camera": "free_orbit",
  "appearance": "none",
  "radar": "lowest_sweep_velocity_couplet"
}
```

`lowest_sweep_velocity_couplet` means that the package carries points placed
by this method on the lowest Doppler sweep of archived volumes, that each
point is the middle of a velocity signature at a stated height, and that no
source published it as a position. The marker does not read the radar points.
Both validators refuse a version 4 package whose `positions` is anything but
`survey_time_anchors`.

`radar_sources` holds the address of the bucket, the name, object key, size
and SHA-256 of every volume read, and the object key, size and SHA-256 of the
file the position of the radar was read from.

The geometry gains a fourth role.

| Geometry | Role | Meaning |
| --- | --- | --- |
| Zero or more Points | `radar_couplet_center` | The center of the pair of one placed sweep. It is not a position of the tornado |

Each point names its `volume` and gives `utc` to the second, the
`height_above_antenna_m` of the beam center, the `beam_height_m` from top to
bottom, the `beam_width_m` from side to side and the `range_m` from the
radar, with a `basis` of `radar_signature`. A pin keeps its whole minute. A
radar point keeps the second of its sweep, as a footage anchor does. A radar
point may lie outside the clock of the package, as the point of 23:22:07 UTC
does. The package holds no line with a radar role.

A bundle member `radar_track` holds the parameters of the method, the
position of the radar with its source, the statement that the terms of the
archive ask for, the gaps of the archive with the two short files, and one
entry for every volume read. An entry gives the volume with its size and
SHA-256, the first and last time of the sweep, the azimuth of the seam, the
Nyquist velocity of the sweep, the two gates with their azimuth, elevation,
slant range, time, stored value and unfolded value, the distance between
them, the velocity difference and a `result` of `placed`, `in_doubt` or
`not_placed`. An entry above the floor adds the center, its time, its height,
both beam sizes and its range. It also adds the center, the distance from the
center of the method and the velocity difference under each variant.
`radar_track` is the name of the member and is shown to no visitor.

The first form of this note listed fewer fields. The elevation and the time
of each gate, the Nyquist velocity of the sweep, the range of the center, the
distance of each variant and the statement were added when the package was
built. With them both validators work out again the result of each sweep,
the time of its center, its height and both beam sizes, and they refuse a
member that disagrees with its own gates.
[The package guide](event-replay-packages.md#radar-points) gives each check
and its tolerance.

A radar point carries no text of its own. Both validators refuse a radar
point with a label, a name, a title or a note. They also refuse a radar
point with any other basis, a point without a placed entry and a placed
entry without a point, a point for an entry in doubt, a placed entry whose
own variants put it in doubt, a point whose time lies outside its sweep, a
point without a height or a beam size, and an entry below the floor that is
not marked `not_placed`. The rule of version 3 against the words observed,
surveyed and measured covers every text of the member. The member
`clock_notes` does not change.

## What a visitor sees

The scene draws each placed radar point whose sweep lies inside the clock, in
a shape and a color of its own, apart from the pins. In the trial that is 11
points. The page writes the label of a point from its numbers alone: the time
to the second, the height of the beam center above the antenna and the width
of the beam from side to side, both rounded to 10 m. A point appears when the
clock reaches the time of its sweep and stays. No point is marked as the
current one, because a sweep is 19 seconds of a volume that takes five
minutes. The points are not joined, and the marker keeps to the survey
anchors.

The page writes the legend of the radar points with the name of the radar and
the limit between the two gates from the package, in these words:
"Radar track of the parent circulation. KTLX, lowest sweep. A rule of the
museum places each point halfway between the two radar gates, less than 1.85
km apart, whose velocities differ most near the damage path, at the height
given. It is not a position of the tornado." The word tornado appears nowhere
else in the text the replay gives on the radar points. The section on the
page of the event holds it once, in the sentence that says the same.

A second text always shows beside the clock, with the notes. It says
that the archive holds no KTLX volume between 23:00:52 and 23:16:33 UTC, that
the files of 22:44:04 and 23:00:52 are cut short, and that a sweep the method
leaves in doubt has no point.

The page of the event lists every volume read with its result. A placed
sweep is listed with the time, the height, both beam sizes and the range. A
sweep in doubt or not placed is listed with the reason, and it has no point
in the scene. A list under the scene gives every radar point at every width,
as it does the pins. A wide scene also writes the label beside a point where
the labels of the rows leave room. The point of 23:22:07 UTC lies before the
clock starts, so the list gives it with that remark and with no button. The
scene shows no velocity, no velocity difference and no wind. It draws each
point on the flat plane of the outline and not at its height, because the
package has no height of the ground, and the text above the list says so. The
list carries the statement the terms of the archive ask for.

## What stays out

The track gives no position of the tornado, no path of the tornado and no
size. It moves no pin and shapes no leg between two pins. It reads one
elevation of one radar, so it says nothing of the circulation above the
lowest sweep and nothing of KCRI, the second WSR-88D that Burgess and
colleagues used. It uses no reflectivity and no spectrum width. It hosts no
radar image. It closes none of the gates of the
[reconstruction plan](reconstruction-plan.md).

## The build

The Python of the repository uses the standard library alone, and the build
keeps to that. The trial used numpy and pyproj beside MetPy, and all three
stay outside the repository. The build writes its own placement on the
ellipsoid, by the direct and inverse formulas of Vincenty (1975),
[DOI 10.1179/sre.1975.23.176.88](https://doi.org/10.1179/sre.1975.23.176.88),
which resolved through the handle service at 07:37 UTC on December 26, 2026.

| Part | Holds |
| --- | --- |
| `atlas/level2.py` | A reader of the 1999 volume layout: the header, the records and the radials of Message Type 1. It is in the repository with its tests |
| `atlas/radar_couplet.py` | The place of a gate, the corridor, the unfolding, the mending, the pair and the three variants. It is in the repository with its tests |
| `atlas/radar_track.py` | The cutter of the extract, the reader of the kept extract, the run of the method on every box of it and what a package carries of the result. It is in the repository with its tests |
| `atlas/survey_anchors.py` and `web/survey-anchors-model.mjs` | The checks of replay manifest version 4, for the build and for the browser. They are in the repository with their tests |
| `web/events/bridge-creek-moore-1999-bundle.json` | The package of the event, with its 12 radar points and the member `radar_track`. It is in the repository |
| `web/survey-anchors-scene-model.mjs` and `web/survey-anchors-view.mjs` | The words of the radar points, their diamonds in the scene, the list under it and the text on the archive. They are in the repository with their tests |
| `atlas/bridge_creek_moore_page.py` | The section on the radar volumes, with the reason for every sweep that gives no point. It is in the repository with its tests |
| `exhibits/bridge-creek-moore-1999/ktlx-lowest-sweeps.json` | An extract of the 20 volumes, in the repository. For each one it holds the name, the object key, the size and the SHA-256, the Nyquist velocity and the code for the step of the stored velocities, the range of the first gate of the sweep and the gate spacing, the mean elevation of the sweep, its first and last time, the azimuth of the seam and the count of radials kept and left out, the place of the box in the sweep by its first radial and first gate, and for the radials and gates of the box the azimuth, elevation, time and stored velocity bytes. It also names the outline, the plane, the radar position, the numbers of the method it was cut with and the step at which a sweep or a box is refused |
| `exhibits/bridge-creek-moore-1999/radar-track.json` | The parameters of the method, the radar position, the 20 volumes with their sizes and SHA-256, the gaps of the archive and the step between two radials at which a sweep or a box is refused. It is in the repository |
| [The record of December 26, 2026](../research/bridge-creek-moore-radar-track-2026-12-26.md) | Every volume with its SHA-256, the box of every sweep, every pair with its center and its variants, and the centers against the package, with a test that computes its tables again. It is in the repository |

The repository keeps the extract and not the volumes, which are 47 MB. The
box of a sweep holds 17,686 to 19,982 valid gates, about 380,000 in all, and
the extract is a file of 935,961 bytes. The command
`python -m atlas.radar_track --volumes` with a directory cuts the extract
again from the 20 volumes. It compares each with the size and the SHA-256
that `radar-track.json` lists before it reads one, and writes nothing when
one differs. The extract names by SHA-256 the file of the outline and the
ring taken from it. It also names the origin of the local plane, the radar
position, the numbers of the method that set its boxes and the step at which
a sweep or a box is refused. It is not read
when one of them differs from what `radar-track.json` and the package give,
or when its volumes or its statement differ from those of `radar-track.json`.
The build computes the track from the extract and fetches nothing.

The unfolding is tested first on sweeps written for the test, whose answers
are known: a circulation of known center and strength folded at the Nyquist
velocity, the same with a sharp boundary across the box, the same with gates
below threshold, the same with the seam inside the box, and a field with no
circulation. The real volumes are read after those tests pass. If a test
shows a rule of this note to be wrong, this note is corrected first and the
code then follows it.

The placement holds every velocity in whole hundredths of a meter per second.
Two equal differences then compare as equal, and the rules of steps 6 and 8
for a tie apply as written. The trial compared floating point numbers. On the
20 volumes and on the two beside them, the placement and the trial take the
same two gates under the method and under each of the three variants.

## What the build has to show

1. A test writes a volume in the 1999 layout with known values and reads
   every one of them back, and a volume cut short inside a record gives its
   whole records and the count of bytes left over. Where the 20 volumes are
   present by their SHA-256, the reader gives the counts of records and
   radials of this note. `tests/test_level2.py` does both, and it reads the
   volumes from the directory that `ATLAS_LEVEL2_VOLUMES` names.
2. On the sweeps written for the test, the center lies within one gate and
   one radial of the known center, and the field with no circulation is not
   placed. A pair across the seam stops the build.
   `tests/test_radar_couplet.py` does that. Where the 20 volumes are present,
   it also computes the first table of this note again from them, with the
   counts this note gives beside it.
3. A test computes every pair, every center and every result from the
   extract, with the steps and the numbers of this note, and compares them
   with the package. Where the volumes are present, it cuts the extract
   again and compares it with the kept one. `tests/test_radar_track.py`
   computes the first table of this note from the extract with no volume
   present, and it cuts the extract again where the volumes are.
   `tests/test_radar_track_package.py` computes every entry again from the
   extract and compares it with the kept bundle, and it holds each radar
   point to the center of its entry.
4. The research record lists every volume with its SHA-256, and a test
   computes its tables again. `tests/test_radar_track_record.py` does that
   from the extract, and it holds the second table of this note to the
   record.
5. Browser tests at 390 and 1280 px find the time, the height and the beam
   width on every radar point, the legend word for word, the text of the
   gap, no point for a sweep in doubt and no line between two radar points.
   They read the list of the page and find every volume with its result.
   `tests/browser/replay-radar-points.test.mjs` does that. It reads what the
   scene draws from the calls the page makes on its canvas.
6. A browser test fails when the word tornado stands in a label of a radar
   point or anywhere in the legend but its last sentence. Each refusal the
   coverage section lists has a mutant of its own that fails both
   validators, among them a radar point with a label, a point outside its
   sweep, a point without a height, a point for a sweep in doubt, a placed
   entry whose variants put it in doubt and a `positions` value other than
   `survey_time_anchors`. `tests/fixtures/radar-track-synthetic.json` lists
   those changed packages, 141 in all, and `tests/test_radar_points.py` and
   `tests/survey-anchors-model.test.mjs` show that both validators refuse
   each. The browser file of item 5 holds the labels and the legend to this.
7. The pins, the legs and the notes of the package do not change, and a test
   shows the marker where it stood at every second of the clock, with the
   radar points present. `tests/test_radar_track_package.py` takes the radar
   part out of the kept bundle and holds what is left to the SHA-256 of the
   version 3 bundle. `tests/survey-anchors-model.test.mjs` compares the
   marker of the package with the marker of the same package without its
   radar part at each of the 4,921 seconds of the clock.
8. The El Reno package and the version 3 fixture pass unchanged. Their tests
   do that. One premise of two of those tests changed. Version 4 is now a
   known version, so the version they try as unknown is 5.
9. The counts of the museum keep three things apart. The track adds no
   replay, no funnel estimate and no reconstruction.
