# Tornado Atlas

An interactive museum of historical tornadoes, built around source records, documented paths, footage and the questions those records leave open.

<a href="https://t92t1914.github.io/tornado-atlas/atlas.html"><picture>
  <source media="(min-width: 900px)" srcset="docs/atlas-overview-obscur-wide.png">
  <img src="docs/atlas-overview-obscur-narrow.png" width="960" alt="Tornado Atlas, a museum of historical tornadoes. United States: 80,318 records from 1950 to 2025 in the NOAA Storm Events Database, 79,142 of them with a map position. Japan: 2,914 cases of the Japan Meteorological Agency from 1961 to 2026, 1,577 of them classified as tornadoes. China: 738 cases from 2003 to 2019 in version 2 of the database of Zhang and colleagues. Tornado exhibits: source dossiers on 7 tornadoes from 1955 to 2013. Counts are of source records as of December 2026, and one tornado can have several.">
</picture></a>

The counts are read from the published catalogue, the Japan and China indexes
and the exhibit manifest as of December 2026.
[Explore the atlas](https://t92t1914.github.io/tornado-atlas/atlas.html) or see
[how the figure is drawn](docs/mechanism.md#collection-overview).

The museum is a place to look up a storm, follow where it went, see the evidence behind its history, and eventually explore a reconstruction of what it looked like. This project is the start of that work.

The long term goal is to animate individual tornadoes as they unfold along their
documented paths, with their changing appearance reconstructed where photographs
and footage support it. The work starts with the most infamous storms and moves
outward. One shared playback system will support separate event
packages, so the collection can grow without rebuilding the application for
every tornado. The [reconstruction plan](docs/reconstruction-plan.md)
explains the approach and what still needs to be built.

The atlas contains 80,318 NOAA source records covering US years 1950 through 2025. The first detailed exhibit is **El Reno, Oklahoma, on May 31, 2013**, with an interactive geographic timeline, the published NWS outline and center path, 45 photographs linked to damage survey locations, a separate comparison gallery with nine photographs, two credited storm photographs, a sourced remembrance section, and a footage notebook.

A separate interactive 3D form study starts the visual work, and a wind laboratory explores an idealized rotating field, generic drag force, and a moving passage past a fixed probe. The longer term goal is worldwide coverage with detailed exhibits that grow one storm at a time.

[Explore the atlas](https://T92T1914.github.io/tornado-atlas/atlas.html) · [El Reno exhibit](https://T92T1914.github.io/tornado-atlas/) · [El Reno spatial replay](https://T92T1914.github.io/tornado-atlas/reconstruction.html) · [3D form study](https://T92T1914.github.io/tornado-atlas/study.html) · [Wind laboratory](https://T92T1914.github.io/tornado-atlas/wind.html)

[Read in another language](https://github.com/T92T1914/T92T1914/blob/main/TRANSLATION.md).

The [evidence dossiers](https://t92t1914.github.io/tornado-atlas/dossier.html)
connect source records, attributed observations, credited creators and original
media links. Seven accounts cover El Reno, Joplin, Blackwell, Tuscaloosa and
Birmingham, Newcastle and Moore, Udall, and Greensburg. Any catalogue record can
open a source dossier without inventing an event history.
Evidence discovery distinguishes linked photographs, discrete video samples,
chronology, radar and unresolved source disagreements. A media item with an
unknown camera position is not advertised as registered imagery. The
[archive contract](docs/archive-dossiers.md) explains the model and loading path.

The [directory of inspected sources](https://t92t1914.github.io/tornado-atlas/dossier.html?view=sources)
searches source titles, locators, revision records and inspection scope across
the current dossiers. Each result opens its exact dossier revision and retains
the source's access and rights limits. Linked counts describe metadata entries,
not complete source coverage or permission to host the media.

The [local research desk](docs/curator-workflow.md) starts from a record or event,
keeps private notes outside the public tree, and saves drafts with conflict
detection. Its structured intake separates attribution, clocks, location and
rights. A candidate can be previewed, exported and reviewed without downloading
the linked media or treating an unregistered sample as a reconstruction.

The [radar comparison](https://t92t1914.github.io/tornado-atlas/radar-source.html)
checks the complete NWRT source frames. The abrupt echo edge is present in the
published original. All 12 retained PNGs matched their decoded source pixels,
including the legend and printed label. The exact sampled footprint remains
unresolved, and the viewer preserves that distinction.
The reader can step through those twelve observations or play a controlled
display sequence. Their irregular printed time gaps remain separate from the
display pace and the Atlas clock. The [reader record](research/el-reno-radar-reader-2026-10-25.md)
describes image checks, source return and the remaining limits.

The atlas entrance now brings the documentary, spatial replay and wind laboratory
together before the searchable collection. The spatial replay places El Reno's
39 published minute positions on a stage in three dimensions, with orbit controls,
a following camera, a shared clock, available radar and optional recorded observer
context. The route comes from
the source record. The funnel is an illustration, an outline of the joined storm
funnel of the form study drawn at one fixed size and labeled as not a
reconstruction, and the ground is flat.
It is a starting point for the historical reconstruction, not a claim to have
recreated the storm's changing appearance. The [implementation and review notes](research/spatial-replay-2026-09-21.md)
record the tested behavior and remaining gaps of the first version, which drew
the funnel as a cloud of dots.
For two short periods the scene also draws the visible funnel widths that
Wakimoto and colleagues report, about 500 m and then about 800 m, as dashed
circles on the ground around the replay's center position. They are there for
scale and are not footprints. Each is labeled with its source, its definition
and how it was placed.
In those same two periods the scene draws an estimated funnel surface in place
of the illustration. It is the condensation pressure surface computed here
from the vortex that
Bluestein and colleagues (2018) fitted to radar data, sized so that it meets
the ground at each reported width. It is labeled an estimate and is not a
reconstruction of what the funnel looked like. The
[design note](docs/el-reno-funnel-estimate.md) gives each assumption and what
it costs.

A second storm has a replay of a different kind. Bridge Creek and Moore, May 3,
1999, has a published damage outline, and no source read so far gives its
center line or timed positions as coordinates. So
[its replay](https://T92T1914.github.io/tornado-atlas/reconstruction.html?event=bridge-creek-moore-1999)
places the 15 times that Speheger, Doswell and Stumpf (2002) print along the
path. Thirteen are pinned to a midline computed here from the outline and two
are carried as stretches of it. Every position is labeled an estimate,
movement between two pins is labeled interpolation, and the disagreements of
the sources show beside the clock. Four chapters follow the county segments of
Storm Data, each with its killed and injured, and open on a pinned row. The
replay draws no funnel, no width and no wind.
Beside the pins it draws 11 radar points of the parent circulation, each
placed by a [stated rule](docs/bridge-creek-moore-radar-track.md) from one
sweep of the NWS radar KTLX and given with the height of the beam there. A
radar point is not a position of the tornado.
[A page](https://T92T1914.github.io/tornado-atlas/bridge-creek-moore.html)
lists each printed row and its sources, the four county segments, and what the
rule gives on each of the 20 radar volumes. The storm has no evidence dossier,
and the [design note](docs/bridge-creek-moore-survey-anchors.md) of the survey
anchors gives their method and what it costs.

The El Reno replay also has an explicitly selected
[synthetic ground view comparison](https://t92t1914.github.io/tornado-atlas/reconstruction.html?event=el-reno-2013&appearance_view=ground&ground_view=synthetic-front&t=120#replay-appearance).
Two declared cameras project the same authored changing form through an explicit
pinhole lens. The existing clock drives it, with complete analytic reference
images at three comparison instants. This exercises camera lock, source framing
and comparison. It is not recorded El Reno appearance or a physical simulation.
The [camera contract](docs/ground-view-reconstruction.md) explains the geometry,
independent reference construction and historical inputs still missing.

The funnel renderer now also has a formation and decay study through those same
cameras and clock. One illustrative supercell scenario separates assumed
circulation from visible condensation, surface dust and the cloud base. Form
Study lets the visitor compare reduced condensation at the same circulation,
then seek through development and erosion. The `world-v1` presentation adds a
fixed light direction, coherent density texture and a synthetic ground surface
to that shared scenario. Its `form-4` experiment links retain that earlier lighting
version as well as the `genesis-v1` model. `form-5` links retain the broader
`reference-v1` presentation informed by the permitted documentary photographs.
The [reference notes](docs/reference-form-study.md) identify its sources,
material approximation and remaining historical gate.

Fresh Form Study experiments save as `form-8` with the `storm-v3` presentation.
Its continuing cloud, condensation detail and low dust use one analytic
material transport in authored scene units. The formation schedule over thirty
seconds and replay clock mapping stay the same. An opaque scene keeps its
authored exposure when Clair or Obscur changes the reading interface. The
[storm scene notes](docs/storm-scene-study.md) explain the shared flow, bounded
integration, how the funnel widens into a lowered cloud base, capped bright
margins, illustrative ground parcels and limits.
Earlier `form-1`, `form-2`, `form-3`, `form-4`, `form-5`, `form-6` and `form-7` links and the six analytic camera references
keep their previous drawing behavior. The separate Procedural funnel
simulation remains available.
The [form study notes](docs/visual-form-study.md) explain the drawing,
versioned links and verification boundary. The
[source decision](research/formation-study-2026-10-27.md) separates scientific
context from authored timing. These are synthetic scene improvements, without
measured sunlight, terrain, atmospheric dynamics or a newly qualified
historical El Reno interval.

A synthetic formation view also offers a contextual comparison in Form Study.
It opens the selected presentation paused and shows the requested and opened
study times. The nearest supported step can differ by at most 0.015 authored
study seconds. Form uses its own camera and drawing defaults. Its condensation
comparison changes visibility while retaining the same assumed circulation at
that opened phase. This link does not match a historical exposure or camera.
Ordinary navigation preserves Replay time, the selected synthetic camera and
footage source for browser Back.

The spatial replay keeps selected footage moments and observer times in browser
history. Back and Forward restore the clock paused. Scrubbing or pausing updates
the current address, so reloading does not return to an earlier footage choice.
These links preserve navigation time, not new historical timing accuracy.

The documentary and spatial replay now share selection of the source version and clock
restoration. Switching a source closes its player and leaves gaps unassigned.
The form study also has two bounded authored windows separated by an empty gap,
using the same wall clock model as geographic playback. The published historical
register remains one source and seven paused samples. It now also carries a
[shot register](research/robinson-shot-register-2026-11-16.md) of that source's
four passages, read from a cut review of the whole upload. The passages follow the
upload's caption clock. That clock changes its basis at least once, and which basis
matches the true time is open. See the
[shared playback acceptance record](docs/shared-playback-acceptance.md) for
the software checks and the evidence still needed for historical appearance.

The spatial replay now shows what appearance evidence is available at its
selected time. At one of the seven checked El Reno frames, it shows the
source observation and a link to the original upload. In the gaps, it says
that appearance is unknown instead of carrying the last frame forward. A
versioned optional appearance timeline can drive the same clock and form
renderer for qualified bounded intervals. Its observed, interpolated and
illustrative states have separate labels. The published El Reno package has
no such interval. The [appearance package contract](docs/event-replay-packages.md#optional-appearance-timeline)
sets out the admission requirements and rendering limits.

At three Nolte instants reported by the creator, the replay displays the complete
permitted JPEG with its caption, credit and item permission. Each selected copy
is checked before display and can be enlarged through the existing source viewer.
The fourth still and movie remain external links. Photographs are not held across
gaps, and these discrete observations do not supply calibrated tornado geometry.

The same replay clock now opens the El Reno event account at its documented
chapters and shows the latest reviewed warning bulletin issued by the selected
time. Chapter buttons, Previous and Next use published map minutes and stay in
browser history. The source's wording of the event time remains beside the map seek
time where they differ. Bulletin issue time is identified separately from any
earlier observation described in its text. The original account and bulletin
remain one click away. The new panel does not turn their prose into additional
tracked positions or appearance observations.

The replay also opens the existing damage survey beside the historical player.
Selecting an observation keeps the current clock, exposes its NWS record and
linked photographs, and marks its recorded location with an outlined diamond
in the scene. The survey location stays fixed while the tornado center moves.
The recorded assessment has no assigned impact time. Direct links, reload and
browser history retain both the observation and replay moment. The inspector
opens on request, when a mark is selected in the scene, or when a shared link
already names a survey selection.
Unavailable photographs keep the original record and source routes.

The scene also marks every survey record in view with a small open diamond,
336 at the whole path, and the one located fatality record with a filled
diamond and a written label in the record's own words. A press on a mark, or
on that label, selects its record in the inspector and leaves the visitor in
the scene. Survey records that share a place take turns. From the keyboard, period
and comma move a ring across the marks and Enter selects the ringed one. A
mark is a recorded location. It shows no rating, no time and no extent.
Photograph and study modes leave the marks out, apart from a fatality record
selected in the inspector.

The replay now opens events through a versioned evidence package. Its clock,
source identity and bundle must agree before the scene loads. The event selector
also lists storms without a replay. Joplin opens a source chronology, and a storm
with neither opens a page that links its documentary and says there is no replay yet.
Joplin does not yet have a reviewed replay. The [package contract](docs/event-replay-packages.md)
explains this first reusable boundary and the evidence still required for another
storm. A package mismatch leaves a visible error instead of mixing revisions.

The El Reno page is both a historical account and a reference. Read it in order,
or use the contents list to jump to the path, photographs, damage, remembrance
or sources. The chronology with seven entries links directly to the published map
positions. Named sources explain what each contributes. The page opens
with a photograph of the actual tornado, and all storm and damage photographs
can be enlarged with their credits. The [documentary design notes](research/documentary-design-2026-09-20.md)
and [audience research notes](research/audience-notes-2026-09-20.md) explain the
choices and the limits of the research.

Four seconds of Ray Bohac’s original film now follow the El Reno introduction. The silent passage plays on request and retains its native video controls, original source and reuse record. Blackwell opens with its complete aerial aftermath photograph, while Tuscaloosa opens with the complete published composite from two credited films. The captions keep tornado views, aftermath photographs and forecast documents distinct.

The [Moore radar section](https://t92t1914.github.io/tornado-atlas/moore.html#radar-motion) presents two original NWS KTLX GIF sequences. Each begins with a complete still image and plays on request. Stopping restores the first image. The page’s reported time range differs by one hour from the inspected radar labels, so neither loop is aligned with the Atlas clock. The [source review](research/moore-radar-animation-2026-10-22.md) records the exact objects and unresolved clock conflict.

The path and survey maps now include optional modern USGS roads, towns and
terrain. The shared clock connects the tornado position with the latest
reviewed warning, available radar and published camera samples. Seven preserved
NWS products show how the forecast and warnings changed that day. A matched
MODIS comparison shows the landscape before and after the storm, and survey
photographs include explanations of the recorded damage and its limits.
The [dated research log](https://t92t1914.github.io/tornado-atlas/#corrections)
records additions, corrections and questions that remain open.

Seven checked moments from Dan Robinson's original dashcam upload now connect
to that clock. Select a moment to compare its visible time with the path,
available radar and latest reviewed warning. The original player loads on
request. Unchecked intervals remain unassigned, and no camera coordinates are
inferred from the timestamp. An exhibit search and six short reading guides
help readers find passages and understand timing, viewpoint and rating limits.
The [footage registration record](research/footage-registration-2026-09-21.md)
documents what was inspected.
The [bounded Robinson registration decision](research/robinson-registration-decision-2026-10-04.md) checks two retained clock anchors against the Survey Project's own camera metadata. Sparse positions and directions exist, but the metadata identifies a Vimeo source whose relationship to the selected YouTube upload remains unverified. A continuous appearance interval remains unregistered until video identity, timing, camera calibration and footage inspection are tied together.
The [Survey paper record](research/seimon-el-reno-survey-2026-11-11.md) reads the full text of Seimon and colleagues (2016) and lists each recording the paper places in time, with its published view, figure and timing route. The paper reports timing to one frame for almost all of the Survey's own clips of 15 seconds or more. It publishes no clock offset for any single recording, no numerical camera position and no reuse grant, so it narrows the candidates without registering one. Tim Marshall's view at 23:14:42 UTC is the strongest, because the retained Marshall camera samples agree with the paper's description.

The [Joplin chapter](https://t92t1914.github.io/tornado-atlas/joplin.html) adds
the 2011 warning sequence, the original NWS path figure, credited storm and
damage photographs, and the NWS/NIST investigations. The earlier direct and
indirect death accounts remain distinct from the city's later remembrance of
161 people. Two NIST hospital photographs now compare a standing concrete frame
with failed windows and the loss of hospital function. Their source pages,
separate annotations and reuse basis remain available from the chapter and dossier.
A separate [Home Depot roof case](https://t92t1914.github.io/tornado-atlas/joplin.html#roof-bracing) uses an attributed NIST photograph and annotation to explain how roof loss could also remove wall support. Its observed damage and possible failure sequence stay distinct, with source rights and exact figure derivation recorded.
Individual names, located damage and a timed reconstruction still need further research. The [source and coverage record](research/joplin-foundation-2026-09-21.md)
shows what has actually been checked.

The [Tuscaloosa and Birmingham account](https://t92t1914.github.io/tornado-atlas/tuscaloosa.html) follows the NWS survey through rural Greene County, Tuscaloosa and the western Birmingham suburbs. Three retained county records remain separately inspectable. The account explains warning management, damage estimates and unresolved fatality and clock differences. A [documentary chronology](https://t92t1914.github.io/tornado-atlas/reconstruction.html?event=tuscaloosa-birmingham-2011) sets the survey's approximate start and end beside the shorter interval in the December 2011 assessment's Table 1, which is printed in CST, and leaves their difference open. The [chronology record](research/tuscaloosa-chronology-2026-11-14.md) explains both clocks. Two original NWS radar images and five contextual aftermath photographs can be enlarged with their captions, credits and source links. The photographs show a damaged neighborhood, an apartment complex, a railway bridge, scattered rail cars and a wider view of the aftermath, without assigning camera locations or verified capture times. Photograph coverage is still incomplete, and the account does not claim a registered camera, inspected footage or historical appearance reconstruction.

The Joplin chapter now includes a dated NASA Terra/ASTER aftermath display,
with its false color interpretation and cloud obstruction explained beside
a link to the NWS survey figure and a map of the three Storm Events segments. Tuscaloosa adds a separate USGS Landsat scar rendering.
Its missing acquisition date, legend, scale and registration remain visible.
Both images use the existing enlargement and source routes, with local image
links and readable explanations available without JavaScript. The
[source and display decision](research/satellite-aftermath-depth-2026-10-07.md)
records the exact retained renditions and their reuse limits.

The El Reno survey can also browse observations by approximate distance along the published center line. This spatial order and each point's offset are aids to reading the survey, not impact times or wind measurements. The [method and limits](docs/spatial-survey-order.md) preserve the original record order and source geometry.

## Run locally

Python 3.11 or newer. No additional packages, API keys or map service accounts are needed for the included preview.

From the repository directory:

```powershell
py -3.11 -m http.server 8768 --bind 127.0.0.1 --directory web
```

Open **http://127.0.0.1:8768/atlas.html** for the catalogue, **http://127.0.0.1:8768/index.html#survey-explorer** for the linked El Reno photographs, **http://127.0.0.1:8768/study.html** for the form study, or **http://127.0.0.1:8768/wind.html** for the wind experiment. On macOS or Linux, replace `py -3.11` with `python3`. The museum data, maps, preserved galleries and labs run offline after checkout. Optional USGS reference geography needs a network connection and can be hidden. The 45 linked DAT photographs need access to the original NWS service. If an image fails to load, the assessment and source link stay usable. Source links open external websites. The 3D view needs WebGL 2. The historical pages and wind lab do not.

Filter the atlas by year, reported rating, state or exhibit availability. Search for a locality, source ID or a reviewed name such as Joplin. Select a map point or list entry to inspect the original account and source revision. Numbered groups open a smaller set of records. Clear the selected group to return to the current filters. Each selected record has a direct link that can be bookmarked. The map uses Natural Earth geography without a map service account. Scroll to zoom around the pointer, drag to explore, or pinch on a touchscreen. The atlas, historical path and damage survey share these controls. Arrow keys pan a focused map, + and - zoom, and Home resets it.

Use **Link to this search** to copy or bookmark the filters together with the
selected record. Reopening the link restores the search, and Back and Forward
move between selected records. Temporary map groups and zoom are not saved in
the link. [Try a filtered El Reno search](https://t92t1914.github.io/tornado-atlas/atlas.html?q=El+Reno&year=2013&rating=EF3&state=OKLAHOMA&exhibits=1#record=ncei%3A453682).

Use the shared clock with second resolution to scrub or play the path at 1×, 15×, 60× or 120×. Previous and next still select the 39 published minute positions. Movement between them is explicitly labeled interpolation. Search the research collection for a storm or creator. The shaded outline covers the entire event, so moving the marker does not turn it into a changing funnel model.

Compare two survey photographs, enlarge either one, or filter the collection by subject and the rating in the original NWS caption. The files are unchanged government survey photographs. Locations remain descriptive because exact camera positions and capture times have not been established.

The damage map adds 336 NWS survey records within the published outline. It
starts with the 45 locations that have original DAT photographs. Select a dot,
thumbnail or observation to see the photograph alongside its recorded assessment.
Filter by rating or description, zoom around the selection, and use the observation
link to share the same filters and record. Turn off the photo filter to inspect
all 336 records. Each photograph is joined by its exact parent object and global
ID. Blank event identifiers still prevent a direct event join for the underlying
regional survey, so the map retains its caveat about geographic selection. No capture
times, camera positions or photographer names are invented.

The museum pages offer Clair, Obscur and System appearances. Clair is white
with black text and Obscur is black with white text. Both use gray for
everything secondary and no hue in the reading colors. A fatality record shows
a diamond and a written death count together, so neither depends on color.
Forced colors and text alternatives remain available for map markers. Photographs, radar
and the labeled EF rating colors are not recolored. The wind field and its speed legend use the selected appearance together. Changing appearance redraws a paused field without advancing its tracers or changing the sampled values. Community entries link back to the relevant map or
gallery. The [design and research review](research/linked-evidence-design-2026-09-20.md)
explains the ArcGIS reference, the evidence model and the remaining work.

Interface text, controls and owned map labels request locally installed Inter
at 400, 600 and 700, including genuine italic faces. Without those fonts, the
browser uses its system fallback. The site does not download fonts. Existing
serif exhibit titles, specialized symbols and the typography inside original
photographs, radar and source figures retain their own appearance.

The history now includes eleven linked sections on the storm environment,
circulation, damage, human consequences, reconstruction and community evidence.
The first documented remembrance location is the approximate TWISTEX vehicle
recovery point from the published research account. It can be opened from the
path map and remains fixed as the timeline moves. It is not labeled as an exact
place of death. The [location and reading notes](research/noir-remembrance-2026-09-20.md)
explain the source disagreement and why the other locations remain unknown.
The [fatality record contract](docs/fatality-records.md) defines the reusable
source and display requirements. The [enthusiast research notes](research/enthusiast-priorities-2026-09-20.md)
set priorities for roads, synchronized evidence, before and after views, and
a dated corrections log.

Five other victims have separate location research accounts, without guessed
coordinates. Chaser footage and community discussions can supply leads, but
vehicle identification, camera clocks and landmarks need to agree before a
location is added. A last sighting, an impact and a recovery are separate
observations. The [documentary evidence notes](research/documentary-evidence-2026-09-20.md)
record what was inspected and what still needs original footage review.

Fatality cards also show nearby survey photographs, with their original record
links and a clear distinction between spatial proximity and an identified
vehicle. Henderson's location account includes the conflicting road claims and
the correction within the original forum discussion. The
[September 21 location review](research/fatality-locations-2026-09-21.md)
explains why that evidence still does not support a precise pin.

The source notebook also links two original William T. Hark photographs. Each
entry separates what is visible in the still from the author's caption, keeps
the stated time and named place, and records image processing and review limits.
The [photograph notes](research/source-photographs-2026-09-21.md) explain why
these remain unregistered observations. They do not seek the historical clock
or place a camera on the map, and the copyrighted images remain on their source site.

Form Study opens a paused storm scene over the authored formation schedule. Scrub through its thirty study seconds, turn the camera, compare reduced condensation at unchanged circulation, or switch dust and circulation marks independently. The earlier manual cone, wedge and rope forms remain available, along with the control for visible extent. The drawing has no historical date, physical scale, wind estimate or damage prediction. El Reno's historical appearance reconstruction remains unfinished.

Documentary references load independently of the model. Their updates keep the chosen laboratory control or canvas in place, while scrolling or moving focus releases that position. The [laboratory reading guide](docs/laboratory-reading.md) explains the source and model limits.

## What is implemented

| Part | What you can inspect |
| --- | --- |
| Searchable atlas | World outline, 80,318 US source records, combined filters, grouped map markers, paginated results and linked source details |
| El Reno exhibit | Seven path chapters, 39 timed positions, two credited storm photographs, five footage notes, two notebook entries for original photographs and unresolved evidence questions |
| Bridge Creek and Moore replay | The published NWS damage outline of May 3, 1999, 15 printed times placed as estimates on a computed midline, interpolation between them, seven notes on what the sources say, four chapters by county segment, and 12 radar points of the parent circulation placed by a stated rule from 20 archived KTLX volumes, 11 of them drawn |
| Recorded camera samples | Tim Marshall's published locations and directions, 17 samples inside the playback window, explicit sample ages and gaps |
| History and remembrance | Eleven historical sections, sources for eight names, one approximate vehicle recovery location and five unresolved location accounts |
| Forecast and evidence clock | Seven original NWS bulletins, issue and observation times, optional archived warning polygons, radar and camera sample availability |
| Reference geography | Optional modern USGS roads, place names and terrain beneath historical path and survey overlays |
| Before and after | Original MODIS frames from May 14 and June 2, 2013, a comparison slider, credits and resolution limits |
| Research log | Dated findings, a source contribution form and a preserved link access audit |
| Damage survey gallery | Nine original NOAA/NWS photographs, independent comparison views, enlargement, caption ratings and descriptive locations |
| Survey location explorer | 336 preserved DAT records, 45 original linked photographs, combined filters, zoom, image enlargement and shareable observations |
| Interactive form study | Native WebGL 2 volume rendering, an authored storm scene, earlier manual forms, camera orbit, separate visibility controls and motion that begins paused |
| Wind and force laboratory | Adjustable Rankine vortex, passive tracers, a movable probe, passage experiment over time and generic drag calculations |
| Source catalogue | NOAA NCEI imports, SQLite search, original records, source revisions and SHA-256 checks |
| Browser publication | A compressed static search index and 256 detail files addressed by their content, loaded as needed without a database server |
| Geographic adapter | A bounded NWS KMZ to GeoJSON conversion that preserves coordinate order and sorts time labels |
| Video research collection | Pecos Hank, TornadoTRX and Swegle Studios, with ten initial leads grouped by event |
| Community discussions | Three sourced El Reno arguments and overlooked details, with separate evidence checks and open questions |
| Verification | Python and JavaScript behavior tests, offline bundle and photograph checks, and a GitHub Actions workflow |

This is an early working project. Complete international coverage, documentary exhibits, historically registered 3D storm reconstructions and structural damage models are still ahead. The world outline is a navigation layer for US source coverage. Japanese and mainland Chinese source cases each have a separate browser that preserves their own fields and uncertainty. The video collection records exactly what has been inspected. Adding a video does not mean it has been watched or verified in full.

## Follow the timeline and try the models

El Reno now has an image panel controlled by the same clock as its path. Twelve
reviewed frames from the published NWS radar animation cover all 39 map
positions, using the latest preceding frame within four minutes. The actual
frame age and the interpretation of the filename clock stay visible. The two storm
photographs can be viewed beside the timeline, but remain explicitly untimed.

The documentary map and spatial replay share Tim Marshall's published camera
samples. In the spatial replay, enable the recorded observer layer or choose a
sample to show its square and bearing arrow. Selecting
6:09:38 PM, for example, shows that recorded camera location and moves the
interpolated tornado marker to the same time. Camera samples are held at their
recorded locations for at most 90 seconds, with their age displayed. The marker
then disappears. The arrow shows the reported azimuth, not a measured viewing
cone. The [camera and playback notes](research/camera-playback-2026-09-20.md)
explain the source, gaps and display assumptions.

The observer's source time, bearing and age remain readable when orbiting the
scene. Whole path restores the overview without changing the selected historical
time. This is context from Marshall's metadata, separate from Robinson's footage.
It does not place that video at Marshall's camera or turn the scene with free orbit controls
into a recorded viewpoint.

The [form study](https://t92t1914.github.io/tornado-atlas/study.html) can play and
scrub an authored sequence of changing shapes. The
[wind lab](https://t92t1914.github.io/tornado-atlas/wind.html#component-title)
now has a generic component experiment: choose a load capacity and inspect the
first sampled exceedance, persistent failure state, and rewind behavior.
Its inspection actions pause at the highest sampled load or first sampled
capacity exceedance and open the exact numerical row. A selected passage sample
also shows signed east and north wind components and the direction the air
moves. The arrow has a fixed length and shows direction only. These are model foundations.
They do not reconstruct El Reno's visible evolution or
predict a specific building's damage.

The [Udall account](https://t92t1914.github.io/tornado-atlas/udall.html) follows the separate later tornado of May 25, 1955. Five county records, a historical damage account and the complete regional forecast document remain individually inspectable. The unmatched boundary, conflicting clock labels and different injury totals stay visible. Udall can serve as a documentary reference beside the labs, with no measured model presets or historical replay.

The [Greensburg account](https://t92t1914.github.io/tornado-atlas/greensburg.html) follows the May 4, 2007 nighttime tornado through its warnings, county records and dated recovery accounts. Conflicting boundary coordinates, clock conventions and differently scoped casualty counts remain visible. Original recovery photographs are linked with their unresolved reuse status. A county damage account can sit beside either laboratory without assigning winds or a reconstructed funnel.

Moore's rescue account includes the complete NWS photograph of the command post, credited to Bruce Thoren. Udall's directional damage observations and Blackwell's separately located witness sequences add detail without turning reported debris directions or quiet intervals into a recovered wind field.

Both labs provide native contents for their controls, source context and model limits. The Wind Lab’s tracers with zero background flow follow the circular paths of its stated field, while mixed background flow retains an approximate integrator. The [Moore school account](https://t92t1914.github.io/tornado-atlas/moore.html#schools) distinguishes reported refuge decisions, surveyed building damage and NIST’s interpretation. Those observations do not set the lab’s winds or component capacity.

The [source and model notes](research/timeline-and-simulation-2026-09-20.md)
record what was inspected, the unavailable leads for synchronized video, the
assumptions, and what remains before a historical reconstruction.

The [community section](https://t92t1914.github.io/tornado-atlas/#community)
follows selected forum claims back to primary records. It separates supported
details, disputed interpretations and unresolved leads from the main history.
Readers can inspect each source and see what was actually reviewed.

## Explore the data pipeline

```powershell
py -3.11 -X utf8 -m atlas import-ncei --year-range 1950 2025
py -3.11 -X utf8 -m atlas stats
py -3.11 -X utf8 -m atlas search 'Joplin' --year 2011
py -3.11 -X utf8 -m atlas search 'El Reno' --year 2013
py -3.11 -X utf8 -m atlas search --rating F3 --year 1950
py -3.11 -X utf8 -m atlas export
py -3.11 -X utf8 -m atlas.publication
```

The first import requires a network connection. It discovers the latest publisher revision for each requested year. Raw downloads and the local database live in `data/`, which is excluded from Git. The CLI export goes into `outputs/`. `atlas.publication` builds the browser files in `web/catalogue/` and retrieves the Natural Earth map if it is not cached. Its index is published only after every referenced detail file exists. The export keeps the detail files that the new index and the one before it name, plus any the archive names, and removes the rest.

The [Japan source record browser](https://t92t1914.github.io/tornado-atlas/japan.html) presents 2,914 retained JMA cases, of which 1,577 are explicitly classified as tornadoes. They come from the revision JMA last modified on October 13, 2026, and the [revision record](research/jma-revision-2026-11-13.md) lists what changed from the September 30 revision. The browser's default view shows those tornado records. Other gusts and uncertain phenomena remain available through the phenomenon filter. Japanese place names, F/JEF intervals, missing states and scope of shared counts remain distinct. Search, selected records and the phone's results/record view can be bookmarked. Coordinates remain source fields without an assumed map datum or reconstructed track. These are counts of source records, not unique physical storms or complete national coverage.

The [China source record browser](https://t92t1914.github.io/tornado-atlas/china.html) presents the 738 cases of version 2 of a research database of mainland China tornadoes from 2003 to 2019, published by Zhang and colleagues under CC BY 4.0. Each position is labeled as the authors' geocoded point for a place description, 47 cases give only an approximate date range, and times stay UTC+8 as recorded. The database says its place names, time notes and damage descriptions come from a national yearbook. No reuse terms for it were found on its publisher's pages or in web searches, and the only general notice on those pages is a website footer that reserves all rights, so the browser leaves those columns out. The [record of the yearbook's reuse terms](research/yearbook-reuse-terms-2026-11-22.md) lists what was read. A case is found by its year, date or label. No case is drawn on the map. `py -3.11 -m atlas publish-china --source FILE` checks the retained file's MD5 and SHA-256 and rebuilds `web/china-cases/index.json`.

Retain a record with **Add record to comparison**, then browse and add a second case. Their full source fields and provenance stay available together, including the separate F/JEF scales, reported bounds and uncertainties. The pair stays in the view link while filters or selected records change. The comparison does not combine shared casualty counts or derive wind speeds from damage ratings. On a phone, the two source cards stack vertically.

The [JMA adapter and publication contract](docs/jma-adapter.md) explain the local workflow. `py -3.11 -X utf8 -m atlas import-jma` retains every source case, while `search --country JP` returns only explicitly classified tornadoes. `jma-cases` keeps the other phenomena queryable. `publish-jma --output web/jma-cases` verifies the retained raw bytes and every normalized case before writing the separate browser's index and immutable details. Use `--data-dir PATH` before a command for a separate catalogue. The existing US exporter still refuses international records before writing files. Its map and coverage below remain unchanged.

The September 20, 2026 import includes all 76 annual source files from 1950 through 2025, totaling 80,318 source records. Of those, 79,142 have a usable reported start or end coordinate. The other 1,176 remain searchable without a map point. A row can describe one county's segment of a longer tornado. This is not a count of unique tornadoes or a guarantee that every historical event was recorded. Reporting practices and source completeness vary over time.

Browsers with native gzip decompression load a 3.5 MB compressed index. A readable JSON fallback is included. Spatial grouping bounds the SVG marker count while preserving individual records in the result list. Detail responses use 256 smaller buckets. A filename addressed by its content stays valid for the rebuild that follows it, so a page that is already open keeps working. `tools/check_catalogue.py` fails once `web/` passes 900 MiB, under the 1 GB GitHub Pages allows.

Rebuild the exhibit from the preserved NWS source:

```powershell
py -3.11 -X utf8 -m atlas.exhibit
```

This reuses a local source after checking its integrity, or downloads it if absent. Add `--refresh` to retrieve the mutable source URL again. If the geometry structure changes, the adapter stops for review. The small exhibit JSON and GeoJSON are included in Git so visitors can run the preview without downloading the research archive.

The nine survey photographs are also included. `py -3.11 -m atlas.damage` verifies them and can restore a missing asset from the recorded source. Changed remote bytes or a corrupt existing asset stop the operation for review. It does not silently replace reviewed images. A decoded pixel comparison in the [photograph and survey record join](research/nws-photo-survey-joins-2026-11-11.md) shows that each of the nine is the same photograph as one attached to an NWS Damage Assessment Toolkit survey record, in a separate encoding on the NWS page. The join gives the damaged structure's surveyed point as the DAT records it, not a camera position, so the gallery still carries no camera coordinates or capture times. Each gallery entry names its survey record's object ID, global ID and attachment ID. `atlas.exhibit` and `tools/check_exhibit.py` check those against the retained point and attachment responses, and the gallery offers a link that selects the record on the survey map.

## Why the evidence stays visible

A rating does not give the shape of a funnel. A damage outline does not show the storm's appearance at every instant. An edited video's clock does not necessarily match the time of the event.

The project therefore keeps raw source records separate from curated exhibits. Unknown values stay unknown. F, EF, IF and JEF ratings retain their original scale. Revised source files do not erase previous snapshots. The first exhibit preserves a disagreement between a narrative's ending time and tabulated records instead of selecting one without an explanation.

Future reconstructions will connect specific shots to camera positions and historical times. Observed features, interpretation and illustrative assumptions will remain identifiable. The source work is part of the exhibit.

## Verify it

```powershell
py -3.11 -m unittest discover -s tests -v
py -3.11 tools/check_exhibit.py
node --check web/app.js
node --check web/atlas.js
node --check web/study.js
node --check web/wind.js
node --check web/passage.js
node --check web/damage-view.mjs
node --check web/photo-view.mjs
node --check web/reader-view.mjs
node --check web/timeline-media.mjs
node --check web/community-view.mjs
node --check web/places-view.mjs
node --check web/map-navigation.mjs
node --check web/impact-view.mjs
node --check web/fatality-view.mjs
node --check web/survey-photos.mjs
node --check web/documentary-view.mjs
node --check web/geography-view.mjs
node --check web/damage-explanation.mjs
node --test "tests/*.test.mjs"
py -3.11 tools/check_catalogue.py
```

The quoted pattern runs every Node unit test file directly under the tests folder. It needs Node 22 or newer, because Node 20 cannot expand the pattern itself. CI runs these checks on Node 24. One of the files starts Python through the `PYTHON` environment variable and falls back to `python`, so set `PYTHON` when only the `py` launcher is installed. The browser suite under `tests/browser` is separate, needs `npm ci` and a Playwright browser, and runs with `npm run test:browser`. Node is not needed to serve the museum. Tests cover source corruption, revision replacement, transaction rollback, date and time handling, missing values, rating identity, map bounds, static publication consistency and observation coverage. Synthetic fixtures test the software. They do not validate every historical claim in the source databases.

The El Reno article includes the retained audit as ordinary HTML, with its
September 21, 2026 check date, all thirteen unresolved source links and an
explicit link to the complete raw report. It remains readable without
JavaScript. Publishing checks its counts and source results against that file.
Opening the article does not start another audit request or renew the check
date. The recorded access results do not establish historical accuracy.

Optional network audit: install `requests`, then run
`py -3.11 tools/audit_exhibit_links.py`. The report separates reachable links,
missing pages and unresolved access. `--new-only` keeps the original check date
on unchanged URLs and checks additions. HTTP access does not establish that a
source supports a particular claim. The audit covers the curated exhibit and
fixed page links, not all 80,318 catalogue records.

## Project notes

* [Museum brief](docs/museum-brief.md)
* [Documentary and reference design](research/documentary-design-2026-09-20.md)
* [Timeline evidence and simulation methods](research/timeline-and-simulation-2026-09-20.md)
* [Community discussion methods](research/community-discussions-2026-09-20.md)
* [Individual tornado reconstruction plan](docs/reconstruction-plan.md)
* [Data contract](docs/data-contract.md)
* [Video evidence workflow](docs/video-evidence-workflow.md)
* [Visual form study](docs/visual-form-study.md)
* [Storm scene and shared transport](docs/storm-scene-study.md)
* [Wind and force laboratory](docs/wind-laboratory.md)
* [El Reno history and remembrance](docs/el-reno-history.md)
* [Research claim ledger](research/claim-ledger.csv)
* [Roadmap](docs/roadmap.md)
* [Verification record](docs/verification.md)
* [Source attribution and third party material](THIRD_PARTY.md)

Original software and documentation use the [MIT License](LICENSE). Source data and third party material are handled separately in the attribution record. This is an independent historical project and is not an operational warning service.

## Working with the evidence

The [focused survey workspace](https://t92t1914.github.io/tornado-atlas/survey.html)
keeps the map and photograph inspector together. It uses the same preserved
records as the report. Switching between the report and workspace carries the
selected observation and filters, including a separately documented fatality
record. Selecting an observation or changing a filter updates the address.
Back, Forward and reload restore the visible record, order and filters on both
pages. In the full report, a survey change pauses the running timeline at its
current time before saving the new address. Search typing adds one history
entry per edit session. The source register in the report can also be searched
by publisher, title and evidence note, or narrowed to a collection.

## Engineering behind the museum

The museum applies data and software engineering to the record of tornadoes.
The work has to preserve what a source actually says, build repeatable imports,
keep uncertain associations visible and make a large record collection usable on
a phone as well as a desktop.

- **Data pipelines and provenance.** The [catalogue importer](atlas/catalogue.py) and [publication layer](atlas/publication.py) separate source records, revisions and browser output.
- **Interactive applications.** The [shared playback model](web/playback-model.mjs) connects historical time with the views that have evidence at that moment.
- **Verification and failure handling.** The [checks](.github/workflows/checks.yml) validate records and browser models. External imagery can fail while the preserved assessment remains readable.

These are transferable skills for data engineering and software roles. This
project does not establish meteorological forecasting skill or operational
emergency response readiness. The [responsive design research](research/responsive-evidence-2026-09-21.md)
records the design choices and the validation limits.

See [sharing previews](docs/sharing-preview.md) for the maintained link image and its source.
