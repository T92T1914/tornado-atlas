# The KTLX radar track of A9 as the build places it, December 26, 2026

This record holds what the method of
[the radar track note](../docs/bridge-creek-moore-radar-track.md) gives on 20
archived volumes of the radar KTLX for the tornado the NWS labels A9, on
May 3, 1999. It lists every volume with its SHA-256, the box read from its
lowest Doppler sweep, the pair of gates the method finds there, the center
between them and the three variants that test the center. The tables were
computed on December 26, 2026 from
`exhibits/bridge-creek-moore-1999/ktlx-lowest-sweeps.json`, the extract of the
volumes that the repository keeps, and `tests/test_radar_track_record.py`
computes each of them again. The size and the SHA-256 of a volume are those
the extract gives for it. The last table also reads the replay package and
the marks of the figure record.

A center is the middle of a velocity signature in one sweep of one radar, at
the height of the beam there. It is not a position of the tornado on the
ground. Of the 20 sweeps, 12 are placed, five are in doubt and three are not
placed. Only a placed sweep gives a radar point. The rows of the other eight
show what the method found and nothing more. The replay package of the event
carries the center of each of the 17 sweeps above the floor in its member
`radar_track`, and those of the 12 placed sweeps as radar points. The replay
lists the 12 and draws the 11 whose sweeps lie inside its clock. No page of
the museum shows the center of a sweep in doubt.

All times are UTC. The volumes from `KTLX19990504_000227` on are of May 4.

## The volumes

The volumes are objects of the bucket `unidata-nexrad-level2` of the NOAA
NEXRAD Level II archive, and all 20 were fetched at 02:38 UTC on December 26,
2026. The key of each is its name under its date prefix, such as
`1999/05/03/KTLX/KTLX19990503_231633.gz`. The repository keeps the extract
and not the volumes. [THIRD_PARTY.md](../THIRD_PARTY.md) carries the
statement of the extract.

The sweep is the first of its volume that holds velocity. Radials recorded
after the antenna is back within half a degree of its first azimuth are left
out. The two times are those of the first and the last radial kept, to the
millisecond the file records. The seam is the azimuth of the first radial
recorded, where the first and the last radial kept are neighbors. The mean
elevation is that of the radials kept.

| Volume | Bytes | SHA-256 | Lowest Doppler sweep, UTC | Radials kept | Radials left out | Seam, degrees | Mean elevation, degrees | Nyquist velocity, m per second |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `KTLX19990503_231633` | 2,222,162 | `074e165066599367b707fafb17dbcb9a810465e192eb2bae5b3c4890e86df345` | 23:16:53.366 to 23:17:12.006 | 364 | 3 | 230.67 | 0.451 | 26.10 |
| `KTLX19990503_232134` | 2,268,023 | `4352e30cf8ea0dca3e0eb08ea07a43ec44740dee815fe6ff5d6b1da7e8f1ac78` | 23:21:53.893 to 23:22:12.578 | 366 | 2 | 355.65 | 0.450 | 28.19 |
| `KTLX19990503_232635` | 2,183,811 | `94fca01611aa8c795ef5f5fc71e2afb1f155cf159047130c605790766a5a1a31` | 23:26:54.705 to 23:27:13.346 | 364 | 3 | 126.69 | 0.451 | 26.10 |
| `KTLX19990503_233134` | 2,302,666 | `32b6c6aee96bb3f5b9a0c895c097afff69d4ae617570e35ce06bb5f70325e96f` | 23:31:53.819 to 23:32:12.459 | 364 | 3 | 220.69 | 0.453 | 26.10 |
| `KTLX19990503_233631` | 2,344,124 | `6b831047651437688a0fcae206559c0d1ecb1ede21535401647098bc436cebda` | 23:36:51.077 to 23:37:09.717 | 364 | 3 | 279.89 | 0.452 | 26.10 |
| `KTLX19990503_234129` | 2,305,138 | `21b656eaaceb9547bf0cdc4e19b86c132834d1fded90f5838733c086bd7ac51c` | 23:41:49.176 to 23:42:07.817 | 364 | 3 | 1.19 | 0.451 | 26.10 |
| `KTLX19990503_234626` | 2,316,694 | `fbac60def01d5e27fa6dc769327431d4341a039dbb1954a70066955de5441a95` | 23:46:46.620 to 23:47:05.261 | 364 | 3 | 68.29 | 0.449 | 26.10 |
| `KTLX19990503_235123` | 2,267,842 | `c626e6864e3a7584aac0f1ee6f8440fa6512901ecb512e7834a75caf27208b57` | 23:51:43.315 to 23:52:01.956 | 364 | 3 | 119.18 | 0.451 | 26.10 |
| `KTLX19990503_235621` | 2,338,885 | `6b57a925e9f036495a977c9a85ae58833c3608773ec627a3d8b0438af0974715` | 23:56:41.262 to 23:56:59.903 | 364 | 3 | 196.35 | 0.452 | 26.10 |
| `KTLX19990504_000227` | 2,351,265 | `d2cf81debdf8cfbe7d58c3ee0b20b4a6e5d413808f03bc7676949bc398ce73a7` | 00:02:46.969 to 00:03:05.609 | 364 | 3 | 73.70 | 0.450 | 26.10 |
| `KTLX19990504_000725` | 2,287,786 | `4971472e4153d0b4b1d02b8a1bdf4b074e82ec1c7b854bfb67394c28cfec3e13` | 00:07:44.797 to 00:08:03.438 | 364 | 3 | 148.45 | 0.452 | 26.10 |
| `KTLX19990504_001223` | 2,371,858 | `953f7628ea496697d0ea187a3418972591e950387177d95bcb6666b88f566644` | 00:12:42.827 to 00:13:01.467 | 364 | 3 | 226.89 | 0.454 | 26.10 |
| `KTLX19990504_001721` | 2,413,987 | `c470789a8359d5f9faae4f90b7c70105d7e9ad65be338f723594d2662ba8d20d` | 00:17:40.741 to 00:17:59.382 | 364 | 3 | 304.45 | 0.451 | 26.10 |
| `KTLX19990504_002218` | 2,473,255 | `1d94cbb7680e2ba2e888b098631762cc024924d1e04a0ca3465333dab761bf65` | 00:22:38.490 to 00:22:57.131 | 364 | 3 | 17.97 | 0.452 | 26.10 |
| `KTLX19990504_002716` | 2,482,798 | `ef51199aa6057cdcae5f7e9610bb63a29738541248bf0de3ce208dc368e373b6` | 00:27:36.067 to 00:27:54.708 | 364 | 3 | 87.32 | 0.452 | 26.10 |
| `KTLX19990504_003214` | 2,431,508 | `d50aacee3e03b664dd8814a14c1b2aacec8b8d868d81f445080abeaba59e4564` | 00:32:33.813 to 00:32:52.454 | 364 | 3 | 160.88 | 0.452 | 26.10 |
| `KTLX19990504_003711` | 2,364,125 | `a66c9fc97da8342ed3f55acb37e81ab9c4f769b5558bac9cb52b1e6e59ec9964` | 00:37:31.511 to 00:37:50.151 | 364 | 3 | 234.01 | 0.454 | 26.10 |
| `KTLX19990504_004208` | 2,387,663 | `a086cf44909d0343f627f309006daac1c3101249151a511c1573c431c800bc3c` | 00:42:28.489 to 00:42:47.130 | 364 | 3 | 292.81 | 0.452 | 26.10 |
| `KTLX19990504_004706` | 2,458,057 | `7671b8e29c5d8419463b8517e49792889b1a6b79b90c13dc3412cef7d6268348` | 00:47:26.302 to 00:47:44.943 | 364 | 3 | 6.99 | 0.451 | 26.10 |
| `KTLX19990504_005204` | 2,439,471 | `67a97fdd48f11b899e1cd7dca42a9170758b3be0de66ef5daec1a078d43cb944` | 00:52:24.015 to 00:52:42.656 | 364 | 3 | 79.32 | 0.453 | 26.10 |

## The boxes

The box of a sweep holds every radial and gate with a place inside the
published damage outline or within 3,000 m of it, and three radials and
twelve gates more on each side. Radials are counted in order of azimuth from
98.79 degrees, the direction opposite the mean bearing of the vertices of
the outline. Gates are counted from the first gate of the sweep, whose center
the file puts at a slant range of -375 m, in steps of 250 m. Both counts
start at zero. A gate is valid when its stored byte is above 1. The boxes
hold 17,686 to 19,982 valid gates, 379,230 in all. Three boxes hold the seam
of their sweep.

| Volume | First radial | Radials | Azimuths, degrees | First gate | Gates | Slant range, km | Valid gates | Seam in the box |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `19990503_231633` | 145 | 90 | 242.67 to 330.60 | 44 | 224 | 10.625 to 66.375 | 18,405 | no |
| `19990503_232134` | 145 | 91 | 241.96 to 330.47 | 44 | 224 | 10.625 to 66.375 | 19,747 | no |
| `19990503_232635` | 144 | 90 | 242.53 to 330.38 | 44 | 224 | 10.625 to 66.375 | 19,702 | no |
| `19990503_233134` | 145 | 90 | 242.67 to 330.56 | 44 | 224 | 10.625 to 66.375 | 19,816 | no |
| `19990503_233631` | 144 | 90 | 242.01 to 330.42 | 44 | 224 | 10.625 to 66.375 | 19,676 | yes |
| `19990503_234129` | 145 | 91 | 242.40 to 331.26 | 44 | 224 | 10.625 to 66.375 | 19,863 | no |
| `19990503_234626` | 145 | 91 | 242.31 to 331.17 | 44 | 224 | 10.625 to 66.375 | 19,982 | no |
| `19990503_235123` | 145 | 90 | 242.89 to 330.64 | 44 | 224 | 10.625 to 66.375 | 19,524 | no |
| `19990503_235621` | 144 | 91 | 242.01 to 330.86 | 44 | 224 | 10.625 to 66.375 | 19,521 | no |
| `19990504_000227` | 144 | 91 | 241.92 to 330.69 | 44 | 224 | 10.625 to 66.375 | 19,132 | no |
| `19990504_000725` | 145 | 90 | 242.67 to 330.51 | 44 | 224 | 10.625 to 66.375 | 18,583 | no |
| `19990504_001223` | 144 | 91 | 241.96 to 330.82 | 44 | 224 | 10.625 to 66.375 | 18,836 | no |
| `19990504_001721` | 144 | 90 | 241.92 to 330.34 | 44 | 224 | 10.625 to 66.375 | 18,135 | yes |
| `19990504_002218` | 145 | 91 | 242.40 to 331.17 | 44 | 224 | 10.625 to 66.375 | 17,914 | no |
| `19990504_002716` | 145 | 90 | 242.62 to 330.47 | 44 | 224 | 10.625 to 66.375 | 17,686 | no |
| `19990504_003214` | 144 | 91 | 242.09 to 330.91 | 44 | 224 | 10.625 to 66.375 | 18,202 | no |
| `19990504_003711` | 144 | 91 | 241.92 to 331.04 | 44 | 224 | 10.625 to 66.375 | 18,354 | no |
| `19990504_004208` | 145 | 90 | 242.09 to 330.51 | 44 | 224 | 10.625 to 66.375 | 18,238 | yes |
| `19990504_004706` | 145 | 91 | 242.23 to 331.04 | 44 | 224 | 10.625 to 66.375 | 18,871 | no |
| `19990504_005204` | 145 | 90 | 242.45 to 330.29 | 44 | 224 | 10.625 to 66.375 | 19,043 | no |

## The pairs

The pair of a sweep is the two candidate gates of one group on different
radials, less than 1,850 m apart, with the greater velocity at the greater
azimuth, whose velocity difference is largest after the unfolding and the
mending of steps 6 and 7 of the note. The table gives the velocity of each
gate as the file stores it and as it stands unfolded. The two radials of a
pair were recorded 0.051 to 0.360 seconds apart. A difference below 40 m
per second is below the floor of step 12, and its sweep is not placed.

A velocity difference is a property of the pair under this rule. It is not a
wind of the tornado.

| Volume | Gate at the lower azimuth, degrees | Slant range, km | Time, UTC | Stored, m per second | Unfolded, m per second | Gate at the higher azimuth, degrees | Slant range, km | Time, UTC | Stored, m per second | Unfolded, m per second | Gates apart, m | Velocity difference, m per second |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `19990503_231633` | 287.18 | 16.375 | 23:16:56.293 | -8.5 | -8.5 | 292.10 | 17.375 | 23:16:56.549 | -25.5 | 26.7 | 1,760 | 35.2 |
| `19990503_232134` | 246.88 | 60.625 | 23:22:06.947 | -23.0 | -23.0 | 247.85 | 59.875 | 23:22:06.998 | 23.5 | 23.5 | 1,263 | 46.5 |
| `19990503_232635` | 247.46 | 58.875 | 23:27:00.970 | 16.0 | -36.2 | 248.47 | 58.875 | 23:27:01.022 | 5.5 | 5.5 | 1,038 | 41.7 |
| `19990503_233134` | 249.57 | 54.625 | 23:31:55.308 | -2.5 | -54.7 | 250.58 | 54.625 | 23:31:55.359 | -20.5 | 31.7 | 963 | 86.4 |
| `19990503_233631` | 251.85 | 50.125 | 23:37:08.331 | -21.5 | -73.7 | 252.82 | 49.875 | 23:37:08.382 | 15.0 | 15.0 | 880 | 88.7 |
| `19990503_234129` | 252.25 | 47.125 | 23:42:02.219 | -5.0 | -57.2 | 254.22 | 46.375 | 23:42:02.322 | 10.0 | 10.0 | 1,779 | 67.2 |
| `19990503_234626` | 252.16 | 43.625 | 23:46:56.172 | 7.5 | -44.7 | 253.12 | 43.875 | 23:46:56.223 | -18.0 | 34.2 | 779 | 78.9 |
| `19990503_235123` | 253.74 | 40.875 | 23:51:50.299 | 0.5 | -51.7 | 254.66 | 40.875 | 23:51:50.350 | -16.0 | 36.2 | 658 | 87.9 |
| `19990503_235621` | 255.89 | 38.625 | 23:56:44.343 | 3.0 | -49.2 | 257.78 | 38.875 | 23:56:44.446 | 21.5 | 21.5 | 1,302 | 70.7 |
| `19990504_000227` | 255.67 | 35.375 | 00:02:56.417 | 12.0 | -40.2 | 258.62 | 35.125 | 00:02:56.571 | 12.5 | 12.5 | 1,828 | 52.7 |
| `19990504_000725` | 259.41 | 29.625 | 00:07:50.548 | -22.5 | -22.5 | 261.39 | 28.125 | 00:07:50.651 | -25.0 | 27.2 | 1,800 | 49.7 |
| `19990504_001223` | 260.73 | 27.875 | 00:12:44.573 | 16.0 | -36.2 | 263.63 | 27.875 | 00:12:44.727 | 19.0 | 19.0 | 1,411 | 55.2 |
| `19990504_001721` | 266.57 | 26.125 | 00:17:57.482 | -0.5 | -52.7 | 268.51 | 26.125 | 00:17:57.584 | -23.0 | 29.2 | 882 | 81.9 |
| `19990504_002218` | 272.94 | 22.625 | 00:22:51.739 | -6.0 | -58.2 | 273.96 | 22.875 | 00:22:51.790 | -21.5 | 30.7 | 473 | 88.9 |
| `19990504_002716` | 278.13 | 19.875 | 00:27:45.978 | -5.0 | -57.2 | 279.14 | 19.875 | 00:27:46.030 | -20.5 | 31.7 | 351 | 88.9 |
| `19990504_003214` | 293.42 | 17.375 | 00:32:40.694 | 7.5 | -44.7 | 295.44 | 15.625 | 00:32:40.797 | 12.0 | 12.0 | 1,846 | 56.7 |
| `19990504_003711` | 299.58 | 16.875 | 00:37:34.900 | 7.5 | -44.7 | 300.50 | 16.875 | 00:37:34.951 | -4.0 | 48.2 | 272 | 92.9 |
| `19990504_004208` | 310.74 | 17.625 | 00:42:29.413 | 22.0 | -30.2 | 312.71 | 17.625 | 00:42:29.516 | -14.0 | 38.2 | 609 | 68.4 |
| `19990504_004706` | 293.55 | 13.875 | 00:47:41.194 | -7.5 | -7.5 | 300.45 | 14.125 | 00:47:41.554 | 23.0 | 23.0 | 1,703 | 30.5 |
| `19990504_005204` | 282.92 | 16.625 | 00:52:34.594 | -4.5 | -4.5 | 287.89 | 17.625 | 00:52:34.850 | -24.5 | 27.7 | 1,789 | 32.2 |

## The centers

The center is halfway between the two gates on the local plane of the
package, and its time is halfway between the times of their radials. Azimuth
and range are those of the center from the radar, over the ground on the
WGS84 ellipsoid. The radar is placed at 35.33336 N, 97.27776 W, the position
the volume block of a file of 2025 gives to five decimals, and the method
assumes the antenna stood there in 1999. The height is that of the beam
center above the antenna by the model of an Earth of four thirds its radius.
The beam is the slant range times 0.95 degrees from top to bottom and times
1.25 degrees from side to side.

The coordinates are printed to five decimals, about one meter. No center is
known that closely. The beam of the 17 sweeps above the floor is 360 to
1,314 m from side to side.

The three columns before the result describe the mending. They give the
count of gates it moved by one Nyquist interval, the count of its passes,
the last of which moves no gate, and the count of breaks it left in the box.

| Volume | Time, UTC | Longitude W | Latitude N | Azimuth, degrees | Range, km | Beam center above the antenna, m | Beam, top to bottom, m | Beam, side to side, m | Gates moved by the mending | Passes | Breaks left | Result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `19990503_231633` | 23:16:56 | 97.45243 | 35.38450 | 289.7 | 16.86 | 146 | 280 | 368 | 1 | 2 | 21 | not placed |
| `19990503_232134` | 23:22:07 | 97.88775 | 35.12285 | 247.4 | 60.24 | 676 | 999 | 1,314 | 1 | 2 | 7 | placed |
| `19990503_232635` | 23:27:01 | 97.87646 | 35.13278 | 248.0 | 58.87 | 656 | 976 | 1,284 | 1 | 2 | 18 | in doubt |
| `19990503_233134` | 23:31:55 | 97.84136 | 35.16424 | 250.1 | 54.62 | 595 | 906 | 1,192 | 1 | 2 | 44 | in doubt |
| `19990503_233631` | 23:37:08 | 97.80083 | 35.19547 | 252.3 | 49.99 | 531 | 829 | 1,091 | 2 | 2 | 43 | placed |
| `19990503_234129` | 23:42:02 | 97.76924 | 35.21079 | 253.2 | 46.74 | 487 | 775 | 1,020 | 2 | 2 | 47 | placed |
| `19990503_234626` | 23:46:56 | 97.73634 | 35.21486 | 252.6 | 43.74 | 448 | 725 | 954 | 1 | 2 | 31 | placed |
| `19990503_235123` | 23:51:50 | 97.70978 | 35.23229 | 254.2 | 40.87 | 412 | 678 | 892 | 1 | 2 | 22 | placed |
| `19990503_235621` | 23:56:44 | 97.69229 | 35.25316 | 256.8 | 38.74 | 386 | 642 | 845 | 2 | 2 | 35 | placed |
| `19990504_000227` | 00:02:56 | 97.65527 | 35.26209 | 257.1 | 35.24 | 343 | 584 | 769 | 2 | 2 | 23 | in doubt |
| `19990504_000725` | 00:07:51 | 97.59065 | 35.28944 | 260.4 | 28.87 | 271 | 479 | 630 | 0 | 1 | 19 | in doubt |
| `19990504_001223` | 00:12:45 | 97.58126 | 35.29880 | 262.2 | 27.86 | 281 | 462 | 608 | 0 | 1 | 19 | placed |
| `19990504_001721` | 00:17:58 | 97.56475 | 35.32291 | 267.5 | 26.12 | 241 | 433 | 570 | 1 | 2 | 41 | placed |
| `19990504_002218` | 00:22:52 | 97.52755 | 35.34545 | 273.5 | 22.75 | 205 | 377 | 496 | 2 | 3 | 54 | placed |
| `19990504_002716` | 00:27:46 | 97.49394 | 35.36006 | 278.6 | 19.87 | 176 | 330 | 434 | 12 | 3 | 42 | placed |
| `19990504_003214` | 00:32:41 | 97.44315 | 35.39462 | 294.4 | 16.50 | 143 | 274 | 360 | 3 | 2 | 89 | in doubt |
| `19990504_003711` | 00:37:35 | 97.43858 | 35.40938 | 300.0 | 16.87 | 146 | 280 | 368 | 1 | 2 | 37 | placed |
| `19990504_004208` | 00:42:29 | 97.42260 | 35.43898 | 311.7 | 17.62 | 167 | 292 | 385 | 2 | 2 | 27 | placed |
| `19990504_004706` | 00:47:41 | 97.41476 | 35.39053 | 297.0 | 13.97 | 119 | 232 | 305 | 0 | 1 | 11 | not placed |
| `19990504_005204` | 00:52:35 | 97.45920 | 35.37437 | 285.5 | 17.11 | 149 | 284 | 374 | 0 | 1 | 17 | not placed |

## The variants

Step 13 of the note places each sweep above the floor three more times, each
with one rule changed: with gates joined across diagonals in the unfolding,
without the mending, and with a pair limit of 1,400 m. A sweep is in doubt
when the center of a variant lies more than 1,000 m from the center of the
method, or when the pair of a variant is below the floor. For each variant
the table gives its velocity difference and the distance of its center from
the center of the method on the ellipsoid.

| Volume | Diagonals joined, m per second | Away, m | No mending, m per second | Away, m | Pair limit of 1,400 m, m per second | Away, m | Farthest variant, m | A variant below the floor | Result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `19990503_232134` | 46.5 | 0 | 46.5 | 0 | 46.5 | 0 | 0 | no | placed |
| `19990503_232635` | 41.7 | 0 | 54.2 | 49,664 | 41.7 | 0 | 49,664 | no | in doubt |
| `19990503_233134` | 59.2 | 1,772 | 86.4 | 0 | 86.4 | 0 | 1,772 | no | in doubt |
| `19990503_233631` | 67.2 | 442 | 88.7 | 0 | 88.7 | 0 | 442 | no | placed |
| `19990503_234129` | 59.7 | 930 | 50.2 | 487 | 64.2 | 391 | 930 | no | placed |
| `19990503_234626` | 60.7 | 463 | 78.9 | 0 | 78.9 | 0 | 463 | no | placed |
| `19990503_235123` | 69.2 | 512 | 87.9 | 0 | 87.9 | 0 | 512 | no | placed |
| `19990503_235621` | 70.7 | 0 | 67.2 | 125 | 70.7 | 0 | 125 | no | placed |
| `19990504_000227` | 57.2 | 323 | 53.2 | 1,513 | 51.7 | 335 | 1,513 | no | in doubt |
| `19990504_000725` | 49.7 | 0 | 49.7 | 0 | 39.2 | 792 | 792 | yes | in doubt |
| `19990504_001223` | 55.2 | 0 | 55.2 | 0 | 53.7 | 246 | 246 | no | placed |
| `19990504_001721` | 73.2 | 230 | 81.9 | 0 | 81.9 | 0 | 230 | no | placed |
| `19990504_002218` | 88.9 | 0 | 88.9 | 0 | 88.9 | 0 | 0 | no | placed |
| `19990504_002716` | 74.7 | 335 | 59.2 | 217 | 88.9 | 0 | 335 | no | placed |
| `19990504_003214` | 58.7 | 1,444 | 56.7 | 0 | 52.7 | 1,499 | 1,499 | no | in doubt |
| `19990504_003711` | 86.9 | 149 | 92.9 | 0 | 92.9 | 0 | 149 | no | placed |
| `19990504_004208` | 68.4 | 0 | 68.9 | 149 | 68.4 | 0 | 149 | no | placed |

## The centers against the package

The table sets the 17 centers above the floor against the replay package of
the same tornado. The distance along the midline and the distance from it
are those of the point of the midline nearest the center, on the local
plane. The marker is that of the replay at the time of the center. The mark
is the one Figure 1 of Burgess and colleagues (2002) draws for that sweep, as
[the figure record](bridge-creek-moore-figures-2026-12-23.md) reads it, and
the fifteen marks are matched in order to the fifteen sweeps from 23:31:55 to
00:42:29. A mark is a time the paper placed along the damage track and not a
radar position alone. A distance from the midline is followed by the word
inside when the center lies inside the published outline and by outside when
it does not. The sweep of 23:22:07 comes before the clock of the replay
starts and has no marker. It and the sweep of 23:27:01 come before the first
mark and have none. Each cell is rounded from the whole value, so a
difference can stand 0.01 from that of the two cells printed beside it.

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

## What changed from the trial

The note first printed the table of the centers against the package from a
trial that ran before the build. The build gives the same rows but for six
cells, each changed by one in its last digit.

| Time, UTC | Column | Trial | Build |
| --- | --- | --- | --- |
| 23:31:55 | From the midline, m | 283 | 282 |
| 23:42:02 | From the midline, m | 976 | 975 |
| 00:17:58 | Marker at that second, km | 39.34 | 39.35 |
| 00:22:52 | From the midline, m | 160 | 159 |
| 00:37:35 | From the midline, m | 180 | 179 |
| 00:42:29 | From the midline, m | 93 | 92 |

The five distances changed with the place of the radar. The trial placed
the radar at the two values the file of 2025 stores, 35.3333625793457 N and
97.27776336669922 W. The build places it at the five decimals of step 4 of
the note. The two places are 0.42 m apart, with the place of the trial to
the northwest, and every center moves with the radar. The trial kept each
distance to a tenth of a meter in its record and rounded that for the table.
Moved by the 0.42 m and rounded the same way, the centers of the build give
the distance the trial printed in all 17 rows. The file stores both values
in single precision, in steps of 0.0000038 degrees of latitude and 0.0000076
degrees of longitude there, so the five decimals lose less than one step of
either.

The marker changed because the trial rounded it twice, to a tenth of a meter
for its record and again for the table.

No pair, no time and no result changed, and no package or page showed any of
these values.

## Limits

1. The method and its numbers are rules of the note. This record computes
   what they give and does not test them against a published position of
   the circulation.
2. The position of the radar is that of a file of 2025. Nothing in the 1999
   volumes gives it.
3. The record reads the extract and no volume. The extract holds the lowest
   Doppler sweep inside the box and nothing else of a volume, so no other
   elevation, no reflectivity and no spectrum width was read.
4. The times are those the radar recorded for its radials. The record does
   not check the clock of the radar against another clock.
5. Heights are above the antenna. No source of the package gives the height
   of the ground along the path.
6. The comparison with the package is no independent check. The box keeps
   every center near the published outline, the survey times of the package
   were set with the help of radar data, and the marks of Figure 1 rest on
   radar positions and on known damage times together.
