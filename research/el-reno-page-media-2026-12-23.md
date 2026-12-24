# El Reno page: how the hosted photographs and film were prepared

Record of December 23, 2026. The El Reno page shows three storm photographs,
three frames from Nick Nolte's recording, one film still and one short clip.
Until this date their captions also said how each served file was made, how
many bytes it holds and what was inspected. Those notes now live here and in
the dossier, and each caption links to its record. Nothing was removed from
the record. The captions keep the credit, the license, whether a copy was
changed and what is not known about time and viewpoint.

## Where each record is

| On the page | Record |
| --- | --- |
| Storm photographs 1 and 2, Daniel Rodriguez | This document, below |
| Storm photograph 3, Nick Nolte | Dossier entry `nolte-el-reno-documentary-photo`, and below |
| Three frames from Nick Nolte's recording | Dossier entries `nolte-231037-full-documentary`, `nolte-231059-full-documentary` and `nolte-231202-full-documentary` |
| Film still, Ray Bohac | Dossier entry `bohac-opening-film-still` |
| Short clip, Ray Bohac | Dossier entry `bohac-opening-documentary-motion` |
| The archived film both come from | Dossier entry `bohac-archived-extended-film` |

A dossier entry opens at
`dossier.html?event=el-reno-2013&media=<entry>#media-<entry>` on the site. It
gives the SHA-256 and the pixel size of each hosted file, the byte count where
one is recorded, how the file was made from its source, what was inspected and
what was not.

## The three storm photographs

`exhibits/el-reno-2013/storm-photos.json` is the authority for this section.
`python tools/check_exhibit.py` fails when the built exhibit, an original file
or a resized copy differs from it, and `tests/test_el_reno_page_notes.py`
holds this document to the same values.

| Photograph | Original file | Pixels | Bytes | SHA-256 | Retrieved |
| --- | --- | --- | --- | --- | --- |
| 1, Daniel Rodriguez, CC BY 2.0 | `web/assets/el-reno-2013/storm01.jpg` | 5103 by 3402 | 5,017,659 | `0f345ef666729bd9b86d723772f371f0dde7acf9e7b7016896dfdd8c8db2c494` | September 20, 2026 |
| 2, Daniel Rodriguez, CC BY 2.0 | `web/assets/el-reno-2013/storm02.jpg` | 5085 by 3390 | 5,165,716 | `161e5fd99bb19835ab7d9275602116865f1884bc5437350da36d1eb5220e03e6` | September 20, 2026 |
| 3, Nick Nolte, CC BY-SA 3.0 | `web/assets/el-reno-2013/storm03.jpg` | 800 by 450 | 56,622 | `a3cd7a67eb7d3ab91309c71251ce0e9c1c3af71d85147887b9527c438d43e3d5` | October 12, 2026 |

The original files are served unchanged. The link under each photograph and
the enlarged view open the original.

Photographs 1 and 2 are about 5 MB each, and the article shows a smaller
copy of each. `tools/build_storm_reading_versions.py` makes three
copies of each, 640, 1280 and 1920 pixels wide. Each copy is the whole frame,
resized with Lanczos resampling and saved as a progressive JPEG at quality 82.
Nothing is cropped and no image content is added. The browser picks one copy
by the width of the screen.

| Copy | Pixels | Bytes | SHA-256 |
| --- | --- | --- | --- |
| `storm01-640.jpg` | 640 by 427 | 32,967 | `6f5c7b7cef4923cdce231c13aa7e18544a2adc20716f656e5b1d46fbc658315f` |
| `storm01-1280.jpg` | 1280 by 853 | 136,837 | `70d98e714ca26fb780f370d07a0f72d6734d901697a28e43cf3b16ce76d258db` |
| `storm01-1920.jpg` | 1920 by 1280 | 351,061 | `39d1a927df0162ba76b3b92ca7fa3f013ae07e620e60f5dc7cda60cf14b7397f` |
| `storm02-640.jpg` | 640 by 427 | 33,340 | `df83a1047f0db6a0b3c78fb7e8fdbce8540f9556afabdecfd64ec87dd446ae57` |
| `storm02-1280.jpg` | 1280 by 853 | 143,532 | `4b2725bf95b1df663f06a312964167154869156fce4b2ca27c2bf4c25d18f354` |
| `storm02-1920.jpg` | 1920 by 1280 | 376,467 | `4dbc11741eb5466f23fb44f457804394790f408bc532443abdbb15bc8d7b25f2` |

Photograph 3 is narrower than 1280 pixels. No copy is made of it, because a
larger copy would add detail the original does not hold. The article shows the
original file.

## What is not established

No exact time and no viewing direction is established for photographs 1 and
2, and the camera clock is not used to place either on the map. The source of
photograph 3 reports a camera time and an approximate viewpoint. Neither has
been checked here, the photograph has no place on the replay clock and no
funnel width is measured from it.

## Wording that left the page

| Was on the page | Now |
| --- | --- |
| "Reading versions resized and JPEG compressed from the preserved original." | "Shown here resized from the original." The method is above. |
| "Original photograph preserved and displayed in full frame." | "Shown here whole and unchanged." |
| "Exact historical time and viewing direction are not registered." | "The exact time of this photograph and the direction the camera faced have not been established." |
| The pixel size, byte count and SHA-256 of each frame from Nick Nolte's recording, and the note on its clock labels | The dossier entry of each frame |
| How the short clip was cut and converted, and its count of frames | Dossier entry `bohac-opening-documentary-motion` |
| How the film still was saved and which frames of the film were inspected | Dossier entries `bohac-opening-film-still` and `bohac-archived-extended-film` |
