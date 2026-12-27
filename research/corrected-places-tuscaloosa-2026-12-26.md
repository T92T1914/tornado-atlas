# Corrected places: four panels of the Tuscaloosa dossier

Four observations of the Tuscaloosa dossier are the panels of Figure 8 in
Oliveira, Xue and Roberts (2022), frames of a film by Jason Rosolowski. Each
gave `Source-associated roadside/parking-lot view` as the place its source
reports. The caption of the figure names no road and no parking lot. The value
was what the museum sees in front of the tornado in the panels, a strip of grass
beside a paved lot, a row of parked cars and a store.
[The sort of December 25, 2026](reported-value-notes-2026-12-25.md) found them.

The dossier version of December 26, 2026 corrects the four. Each now gives the
place the caption gives. The basis note beside it keeps its words and gains two
sentences. The first calls the roadside or parking lot the setting of the view,
which the museum supplies. The second says that the caption names neither. The
dossier has no coordinate for any of the four panels, before or after. The camera
position the paper reports is a row of its own, `rosolowski-2022-reported-viewpoint`,
and it did not change.

`tests/test_tuscaloosa_corrected_places.py` compares the values and the notes
below with the dossier version that made the correction, and the value with the
quotation above it. No test reads the paper.

## The four panels

Observations `rosolowski-2022-panel-a`, `rosolowski-2022-panel-b`, `rosolowski-2022-panel-c`, `rosolowski-2022-panel-d`.

Source `oliveira-2022-trailing-vortices`, <https://twister.caps.ou.edu/papers/Oliveira_Xue_RobertsBAMS2022.pdf>, the caption of Figure 8 on PDF page 13.

The source gives

> Image sequence showing the Tuscaloosa tornado as it passed just north of the observer

The value before

> Source-associated roadside/parking-lot view

The value now

> The Tuscaloosa tornado as it passed just north of the observer

The basis note before

> Partial published appearance, with no calibrated frame viewpoint. The reported camera context is retained separately.

The sentences the basis note gains

> The museum supplies the setting of the view, a roadside or parking lot. The caption names no road and no parking lot.

The words "source" and "associated" of the value before are left out. They said
that the view goes with the source, which the source link of the row already
shows.

## What stays open

1. The text of the paper says that in Figure 8 the tornado "has just passed to
   the north of the observer" and that the observer is "located immediately to
   the southeast of the tornado". The value follows the caption.
2. The caption covers all four panels at once, so the four rows give the same
   place. The paper gives no place for a single panel.

## Response

The address was requested on December 26, 2026 at 23:43 UTC. It answered with
status 200 and 5,600,639 bytes, SHA-256
`d495402ae2f2b6b883ba4517c89fa83d8158c7a969fad26a5e56b8417f06161a`, the response
the sort of December 25 lists. The quotations above were compared with the text
of that file, and the four panels were looked at in it.
