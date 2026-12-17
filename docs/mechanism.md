# Follow an observation without losing its limits

This conceptual diagram connects a credited source record, its exact locator and
clock claim to checked context and an inspectable replay. It contains no weather
measurement, photograph, new historical registration or scientific result.

A photograph's stated time can remain unresolved when its timezone or camera
position is unknown. The source record keeps that uncertainty rather than assigning
an invented UTC instant. The existing shared replay clock places admitted path
positions and observations while procedural illustrations remain labeled. This
figure creates no additional clock, renderer or source correspondence.

Use the [source dossier](archive-dossiers.md) and
[ground view contract](ground-view-reconstruction.md) for the actual data and
limits. Original photographs, radar colors and film pixels remain unchanged.
The adapter uses the Obscur tokens retained in `docs/obscur-tokens.json`. It does
not fetch mutable theme definitions.

The page starts in Obscur, including without JavaScript. A saved explicit
Clair/Obscur/Auto reading choice remains honored by the existing appearance owner.
Switching appearance does not reset replay, cameras, source selections or history.
The entry graphic stays Obscur in either surrounding appearance.

## Rebuild the graphic

The editable source is [mechanism.json](mechanism.json) and
[tools/render_mechanism.py](../tools/render_mechanism.py). Install the optional
[figure requirements](requirements-figures.txt) in an isolated authoring environment.
They are not application dependencies. Supply genuine Inter Regular 400,
SemiBold 600 and Bold 700 static TTF files from one release. No font files or
machine paths are distributed.

```console
python -m pip install -r docs/requirements-figures.txt
python tools/render_mechanism.py --font-dir /path/to/Inter/extras/ttf
python tools/render_mechanism.py --check
```

`OBSCUR_FONT_DIR` is an optional alternative to the argument. The renderer checks
actual font names, weights and Latin glyph coverage. It exports opaque PNG/SVG
editions at 1800 x 800 for the wide layout and a width of 960 pixels for the narrow
layout, and it rejects labels outside the canvas.
The narrow height follows actual font bounds. The current recorded edition is 960 x 1279.
Labels use at least 30 points at 100 dpi. SVG labels are outlines from those same
files. Adjacent HTML/Markdown supplies selectable text and source links.

The generated `mechanism-rendering.json` records source/adapter hashes, font
hashes, renderer versions, layout and all four output hashes. `--check` compares
committed inputs and outputs without importing the application, downloading fonts
or silently regenerating missing files. A new presentation render is not a new
application or scientific execution. Which image a receiving page actually selects, how readable it is there and
visitor font fallback remain separate checks.

## Collection overview

The README opens on a second figure drawn by the same renderer from
[atlas-overview.json](atlas-overview.json). It states what the Atlas holds, with
the years each source covers:

1. Records of the NOAA Storm Events Database in the United States catalogue,
   and how many of them have a position on the map.
2. Cases of the Japan Meteorological Agency, and how many it classifies as
   tornadoes.
3. Cases of version 2 of the China database of Zhang and colleagues.
4. The tornadoes that have an exhibit and a source dossier.

Each count is of source records as published, not of physical tornadoes. One
tornado can have several records, such as one for each county it crossed.

`tests/test_atlas_overview.py` reads the counts and years from
`web/catalogue/index.json`, `web/jma-cases/index.json`,
`web/china-cases/index.json` and `exhibits/events.json`. It compares them with
the figure config, with the lines the rendering receipt records, and with the
numbers in the README alt text. A rebuild that changes a count fails the test
until the figure is drawn again.

The overview has four cards, with no arrows and no step numbers, because they
are not a route. Each count is a figure, set in Inter Bold at the size of the
title, with its unit and its source in Regular below it, as rule 2 of the Obscur
infographic rules asks. A card stacks its figures at full width. The wide layout
sets the cards two to a row, and the narrow layout stacks them, each as tall as
its own figures. Every line sits on a baseline at a shared pitch, so two cards
whose figures wrap to the same number of lines keep their rows level. Its receipt is `atlas-overview-rendering.json`, which records
the face and size of the title and the figures as drawn, and `--check` covers
both renderings. The images
live under `docs/` because only the README shows them.
