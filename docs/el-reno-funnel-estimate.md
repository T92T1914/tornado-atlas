# El Reno: the funnel estimate in the replay

This note says how the El Reno replay draws an estimated funnel. It was written
before any of the code and brought up to date when the code landed. The
estimate is a shaded surface in the path scene, sized
from the two visible funnel widths Wakimoto and colleagues report and drawn
only in the seconds those widths cover. It is an estimate. It is not a
reconstruction of how the funnel looked, it takes no width, shape or wind from
a rating, and it is not a wind field.

The sources behind it are in the
[dated source record](../research/el-reno-funnel-estimate-sources-2026-12-04.md).
This note takes the values that record lists, makes the choices it left open
and says what each choice costs.

## What a visitor gets

The path scene already draws each reported width as a dashed circle on the
ground around the replay's center position, inside its own period. The
estimate stands on that circle. It is drawn while the whole second of the
replay clock lies in one of the two periods that have a reported width.

| Period, UTC | Reported width | Seconds |
| --- | --- | --- |
| 23:24:38 to 23:24:50 | about 500 m | 13 |
| 23:24:54 to 23:25:06 | about 800 m | 13 |

Nothing is drawn at any other clock. That includes 23:24:51 to 23:24:53, the
three seconds between the periods, because the pages read for this note give no width
for them and a width is never carried to another clock. The surface does not grow
from one size to the other. It is the first size, then nothing, then the
second size.

A short tag inside the scene and a caption under it say that the surface is an
estimate and name its source and its main assumption. The caption is part of
what a screen reader hears for the scene.

## How the surface is computed

The surface is the place where a stated vortex would lower the pressure to the
condensation pressure of the air around it. Four steps give it.

### 1. The wind profile

Bluestein and colleagues (2018, section 4, with Figure 9) fitted a Burgers
Rott vortex to their composite of the radar data from 23:24:01 to 23:26:11
UTC. They specify an azimuthal speed of 81.5 m per second at a radius of
maximum wind of about 800 m. They give no formula. The estimate uses the usual form
of the profile, scaled so that its greatest speed is `V` at the radius `a`.

```
v(r) = V * (a / r) * (1 - exp(-b * r^2 / a^2)) / (1 - exp(-b))
V = 81.5 m per second, a = 800 m
b = 1.2564312, the positive root of exp(b) = 1 + 2 * b
```

The constant `b` is what puts the peak at `a`. A test checks the peak
instead of trusting the constant.

### 2. The pressure that profile implies

The model assumes cyclostrophic balance, which means the pressure gradient alone holds
the air on its circle. The pressure at radius `r` then lies below the pressure
far away by `rho * D(r)`, where `rho` is the air density.

```
D(r) = integral from r outward of v^2 / r
     = C * F(b * r^2 / a^2)
C    = V^2 * b / (2 * (1 - exp(-b))^2) = 8154.7 m^2 per s^2
F(u) = (1 - exp(-u))^2 / u + 2 * integral from s = 1 to 2 of exp(-u * s) / s
```

`F` falls steadily from `2 * ln 2` at the axis to zero far away. A test
compares this closed form with a direct numerical integral of `v^2 / r`.

### 3. The condensation surface

The surroundings are taken to be at rest, with pressure falling with height as
`rho * g * z` and one density from the ground up to the fitted level. Air that is
lifted to the condensation level `h` reaches its condensation pressure there.
Inside the vortex the pressure is already that low at a smaller height. The
surface is where the two agree, and the density drops out.

```
D(R(z)) = g * (h - z),  g = 9.80665 m per s^2
```

`R(z)` is the radius of the surface at height `z` above the ground. It is found
by bisection, since `F` falls steadily and so takes each value at one radius
only. The surface is
narrowest at the ground and widens with height, as Jischke and Parang (1978,
page 86) expect of a funnel that is an isobar under a speed that does not
change with height.

### 4. Sizing it to a reported width

The condensation level is the one free number. It is not taken from a
sounding. For each period it is the level that makes the surface meet the
ground at the reported width `w`.

```
h = D(w / 2) / g
```

| Reported width | Fitted level above the ground | Surface width at 100 m | at 200 m | at 300 m | at 450 m |
| --- | --- | --- | --- | --- | --- |
| about 500 m | 1,057 m | 739 m | 944 m | 1,140 m | 1,447 m |
| about 800 m | 928 m | 1,001 m | 1,197 m | 1,401 m | 1,751 m |

The drawing stops 450 m above the ground. Bluestein and colleagues put the
greatest height their radar scanned in this data set at about 450 m above
ground level (section 2). The fit says nothing above that, so the estimate
draws nothing above it. The top is left open and is not a cloud base.

The drawn width at the ground has to equal the reported width within 1
percent. The model itself returns it within a millimetre.

## What comes from a paper and what the Atlas assumes

| Part | Where it comes from |
| --- | --- |
| The two widths and their periods | Wakimoto and colleagues (2015), sections 4a and 4b, as `exhibits/el-reno-2013/reported-widths.json` holds them |
| 81.5 m per second at about 800 m, and the Burgers Rott name | Bluestein and colleagues (2018), section 4 |
| The top of the drawing, about 450 m | Bluestein and colleagues (2018), section 2 |
| A funnel can lie on the condensation isobar or inside it, and need not follow the surface of greatest wind | Jischke and Parang (1978), pages 84 to 86 |
| The formula of the profile and the constant `b` | Atlas choice. The paper cites Burgers (1948) and Davies-Jones (1986) and prints no formula |
| Cyclostrophic balance, still surroundings and one density | Atlas assumption |
| That the visible funnel is the condensation isobar | Atlas assumption. It is the fast condensation case of Jischke and Parang, and their own model puts the funnel inside the isobar in other cases |
| That each reported width is the width at the ground | Atlas assumption |
| The condensation level | Atlas estimate. It is fitted to the width and is not a measurement |
| That one fit for 23:24:01 to 23:26:11 UTC holds in both periods and at every height drawn | Atlas assumption |
| The center | The replay's center position, interpolated between the NWS minute positions |

## What this choice costs

The estimate is sensitive to its assumptions, and a reader should know how
much before trusting the picture.

1. The first width was measured at an elevation angle of 2 degrees. At the
   reported 4.95 km that is about 173 m above the level of the viewpoint, by
   Atlas arithmetic. The surface is sized at the ground anyway, as the second
   width names no elevation at all. The model's own surface for the first period is
   890 m wide at 173 m. If the 500 m belongs at 173 m instead, this model
   cannot draw a funnel that reaches the ground at all. Its surface would end
   about 77 m up. So the shape near the ground is the least certain part of
   the picture.
2. Bluestein and colleagues say the greatest wind of the symmetric circulation
   may have been only 70 m per second. With 70 in place of 81.5 the fitted
   levels fall to 780 m and 685 m, and the surface at 450 m is 1,836 m and
   2,264 m wide instead of 1,447 m and 1,751 m. The estimate keeps 81.5 because it
   is the value they specify for the fitted vortex.
3. The fitted level moves from 1,057 m to 928 m between two periods with three
   seconds between them. No cloud base moved 129 m in that time. The level takes
   up everything the model leaves out, such as a vortex that was changing,
   condensation that lags the pressure and air that was not uniform.
4. The same balance puts the pressure at the axis about 124 hPa below the
   surroundings, at an air density of 1.1 kg per cubic metre. Nobody measured
   that at El Reno. It is stated so a reader can judge the profile.
5. Tanamachi and colleagues (2013), read as an abstract only, found for another
   tornado that the pressure drop computed from retrieved winds did not
   account for its condensation funnel. A surface computed this way is not a
   measurement of a funnel.

## What the estimate does not show

1. The flow was strongly asymmetric, and the surface is a figure of revolution.
2. Wakimoto and colleagues found the northern edge of the first width hard to
   discern. A symmetric surface cannot make one side less certain than the
   other. The caption of the dashed circle says it, and that caption is shown
   whenever the caption of the estimate is.
3. They saw the weak echo column off the middle of the funnel in the first
   period. A surface on one center hides that displacement.
4. The center is interpolated between minute positions, except at 23:25:00,
   which is a published position.
5. Secondary vortices, rain, debris, the cloud base, light, color and motion
   of the surface are all absent. The surface does not turn.
6. It marks no wind speed, no damage and no footprint.

## How it is drawn

The path scene is a canvas drawn in two dimensions through its own perspective
projection, `sceneProject` in `web/reconstruction-model.mjs`. The page's WebGL
canvas is the separate appearance plane, whose form has no metres and no place
on the map. The estimate needs both, so it goes in the path scene. The
first plan for this step expected a WebGL scene there. The scene that carries scale
is this one.

The surface is a stack of filled rings in one ink at low opacity, from the
ground ring up to the top ring, with the top ring outlined to show the cut.
The full drawing uses 25 rings of 48 points. A scene narrower than 600 px uses
13 rings of 24 points, which is the lighter path for phones. Both have the same
ground ring, the same top and the same total ink.

While the estimate is drawn, the fixed funnel illustration is not. The two
would stand on one point at different scales, and the illustration would read
as part of the estimate. A control beside the illustration's control turns the
estimate off, and then the scene is as it was before.

Photograph mode and the study modes keep only the center marker, as they do
for the dashed circle.

The words follow three rules. The tag and the caption call the surface an
estimate. They name Bluestein and colleagues (2018) for the profile and say
that the surface is assumed to meet the ground at the reported width. Neither
uses the word reconstruction.

## The record in the package

The numbers above belong to El Reno, so they live in the event package and not
in the shared player. `exhibits/el-reno-2013/funnel-estimate.json` joins the
bundle as `funnel_estimate`. It names its kind, `estimate`, the profile with
its two values, its source and locator, the height of the top, and the
sentences the tag and the caption use. The build and the browser validate it
with the same rules. The sizes still come from `reported_widths`, so an estimate
can never be drawn without a reported width behind it. A package without the
record draws nothing and needs no change.

## Checks

1. Model tests: the profile peaks at 800 m with 81.5 m per second, the closed
   form of the pressure matches a direct integral, the fitted levels are the
   two in the table, the ground width returns each reported width, and the
   surface widens with height.
2. Browser tests, at 390 px and 1280 px: no surface at clocks outside the two
   periods, the three seconds between them included. A surface inside each
   period, whose ground ring is within 1 percent of 500 m and of 800 m at the
   scale of the scene. The tag and the caption present with the words above
   and without the word reconstruction. The lighter path at 390 px. At the
   default width: the same ground width from another view, the control, the
   whole second rule, nothing in photograph mode or a study mode, and a
   package without the record.
3. Mutants that must fail those tests: two that widen the surface by a tenth,
   one that draws it five seconds past a period and one whose tag says
   reconstruction. They were run by hand and are not part of the suite.
4. A test holds that the appearance timeline still registers no window and
   that the package declares the same coverage. The estimate is not an
   appearance window and is not counted as a reconstruction anywhere.

## Gates of the reconstruction plan that stay open

The [reconstruction plan](reconstruction-plan.md) asks for these before a
bounded appearance reconstruction is admitted. The estimate closes none of
them.

1. An exact original view or sequence. The estimate uses no photograph.
2. An inspected interval with an edit and timing map.
3. Supported camera registration. The estimate has no camera, and the orbit
   view is not a recorded viewpoint.
4. A quantified clock uncertainty for the exposures.
5. A usable rights basis for the source imagery.
6. A comparison of the rendered view with the registered source, with its
   disagreements recorded.

The plan's next bounded target stays the exposure reported at 23:24:41 UTC,
and it still waits on a calibration record. The published appearance timeline
still has no registered window, and the estimate adds none.

## Literature search

Run on December 6, 2026 through Consensus.

1. Query: `tornado funnel cloud as isobaric surface condensation pressure
   cyclostrophic vortex funnel shape maximum wind speed estimate`. It returned
   Jischke and Parang (1978), listed under Parang alone, and Dergarabedian and
   Fendell, "Estimation of Maximum Wind Speeds in Tornadoes", Tellus, 1970,
   [DOI 10.1111/j.2153-3490.1970.tb00513.x](https://doi.org/10.1111/j.2153-3490.1970.tb00513.x).
   The second was read as an abstract only. It estimates the greatest swirling
   speed from the height of the cloud deck and a photograph of the funnel
   cloud. The Atlas estimate runs the other way, from a wind profile to a
   surface, and their derivation was not read.
2. Full text of Bluestein and colleagues (2018),
   [DOI 10.1175/MWR-D-18-0073.1](https://doi.org/10.1175/MWR-D-18-0073.1),
   read again for the height of the radar data and the wording of the fit.

Wakimoto and colleagues (2015) is
[DOI 10.1175/MWR-D-15-0034.1](https://doi.org/10.1175/MWR-D-15-0034.1) and
Tanamachi and colleagues (2013) is
[DOI 10.1175/MWR-D-12-00331.1](https://doi.org/10.1175/MWR-D-12-00331.1). All
four DOI names resolved on December 6, 2026.
