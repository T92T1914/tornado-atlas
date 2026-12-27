"""Checks for versions 3 and 4 of the replay manifest, which place times a survey printed on a published damage outline.

No source gives these positions. A pin is an estimate that a stated method
placed, and every position between two pins is interpolation. The package says
so on each pin, each row and each leg, and these checks refuse a package that
says anything else. They hold a package to its own declarations. They do not
show that a placement is right.

Version 4 adds radar points beside the pins. A radar point is the middle of
a velocity signature in one sweep of one radar, at the height of the beam
there, as `docs/bridge-creek-moore-radar-track.md` defines it. It is not a
position of a tornado, and the marker never reads it. The checks hold every
radar point to the entry of its sweep in the member `radar_track`, and every
entry to its own numbers.

Either version may also hold a member `history` with the chapters of the
path. A chapter begins on the UTC minute of a pin, so the marker stands on a
printed row when a chapter opens. The member gives every count of injured the
sources print and prefers none.
"""
from __future__ import annotations

import calendar
import math
import re
from datetime import datetime

SURVEY_COVERAGE = {"positions": "survey_time_anchors",
                   "between_positions": "outline_midline_constant_speed",
                   "camera": "free_orbit", "appearance": "none"}
RADAR_COVERAGE = {**SURVEY_COVERAGE, "radar": "lowest_sweep_velocity_couplet"}
RADAR_ROLE = "radar_couplet_center"
RADAR_BASIS = "radar_signature"
RADAR_RESULTS = ("placed", "in_doubt", "not_placed")
# The three placements with one rule changed, in the order step 13 of the note gives them.
RADAR_VARIANTS = ("diagonals_joined", "no_mending", "pair_limit")
RADAR_SOURCE_FIELDS = {"archive", "volumes", "radar_position"}
VOLUME_FIELDS = {"name", "key", "bytes", "sha256"}
FILE_FIELDS = {"key", "bytes", "sha256"}
# A radar point has no field for words, so it carries no label, name, title or note.
RADAR_POINT_FIELDS = {"role", "volume", "utc", "height_above_antenna_m", "beam_height_m", "beam_width_m", "range_m", "basis"}
CENTER_LENGTHS = ("height_above_antenna_m", "beam_height_m", "beam_width_m", "range_m")
CENTER_FIELDS = {"coordinates", "utc", *CENTER_LENGTHS}
TRACK_FIELDS = {"event", "method", "radar", "archive", "entries"}
METHOD_FIELDS = {"earth_radius_m", "earth_factor", "turn_left_out_degrees", "margin_m", "box_radials", "box_gates", "pair_limit_m",
                 "floor_ms", "doubt_m", "doubt_pair_limit_m", "beam_degrees", "effective_beam_degrees", "mending_passes"}
RADAR_FIELDS = {"id", "latitude", "longitude", "site_above_sea_level_m", "feedhorn_above_ground_m", "source", "assumption"}
ARCHIVE_FIELDS = {"statement", "gaps", "short_files"}
RADAR_FILE_FIELDS = FILE_FIELDS | {"retrieved", "stored_latitude", "stored_longitude"}
ENTRY_FIELDS = {"volume", "bytes", "sha256", "sweep", "pair", "result"}
SWEEP_FIELDS = {"start", "end", "seam_azimuth", "nyquist_ms"}
PAIR_FIELDS = {"first", "second", "apart_m", "difference_ms"}
GATE_FIELDS = {"azimuth", "elevation", "slant_range_m", "time", "stored_ms", "unfolded_ms"}
# The numbers of the method that count something.
METHOD_COUNTS = ("box_radials", "box_gates", "mending_passes")
VARIANT_FIELDS = {"name", "coordinates", "away_m", "difference_ms"}
# Software tolerances of the radar checks. None is an uncertainty of a wind, of a place or of a beam.
# The first is for the difference of two velocities the package gives in hundredths.
VELOCITY_TOLERANCE_MS = 0.005
# The checks work a distance out again on a sphere, from places the package rounds, where the build worked on the
# ellipsoid. The two differ by 0.56 percent at most, at the equator. A distance may differ from the one worked out
# again by this share of it and by this many meters. The place of a center may lie this share of its range and this
# many meters from the place halfway between its gates, which is about 600 m at a range of 60 km.
DISTANCE_SHARE = 0.01
DISTANCE_SLACK_M = 3.0
# A beam size is a slant range times an angle, and the package gives it in whole meters.
BEAM_TOLERANCE_M = 1.0
# The position of a radar is the one its file stores, to five decimals of a degree.
STORED_TOLERANCE_DEGREES = 5.5e-6
# Bounds that keep every number the checks compute finite, in the build and in the browser alike. They are wider
# than any radar. They hold a number of the method, a slant range in meters, a velocity in meters per second and
# the least earth radius and Nyquist velocity the checks divide by.
METHOD_LIMIT = 1e9
SLANT_LIMIT_M = 1e6
VELOCITY_LIMIT_MS = 1000.0
LEAST_EARTH_RADIUS_M = 1e6
LEAST_NYQUIST_MS = 1.0
SITE_LIMIT_M = 1e5
SURVEY_ROLES = {"Point": "estimated_anchor_position", "LineString": "derived_outline_midline",
                "Polygon": "published_damage_outline"}
PLACEMENTS = ("outline_tip", "line_crossing", "edge_contact", "junction_point", "stretch")
# A version 3 package registers no appearance, so none of these may be present, even as null.
REFUSED_MEMBERS = ("appearance_timeline", "reported_widths", "funnel_estimate")
OUTLINE_FIELDS = {"role", "source_name", "source_url", "source_sha256"}
MIDLINE_FIELDS = {"role", "source_url", "source_sha256", "derivation", "cumulative_m"}
PIN_FIELDS = {"role", "row", "utc", "display_time", "along_m", "basis", "source_url", "source_sha256"}
ROW_FIELDS = {"id", "label", "place_as_printed", "time_as_printed", "utc", "locator", "placement",
              "reference", "placed_from", "along_m", "range_m", "outline_width_m", "basis"}
LEG_FIELDS = {"from", "to", "basis", "length_m"}
NOTE_FIELDS = {"id", "kind", "quantity", "shown", "statement", "values"}
# Schema 1 of a history member is the one of El Reno, which `atlas/history.py` checks.
HISTORY_SCHEMA = 2
HISTORY_FIELDS = {"schema", "event", "source", "chapters", "injured"}
HISTORY_SOURCE_FIELDS = {"name", "url", "sha256"}
CHAPTER_FIELDS = {"id", "title", "utc", "begins_as_printed", "ends_as_printed", "place_as_printed", "killed", "injured",
                  "locator"}
COUNT_FIELDS = {"count", "locator", "url"}
# Software tolerances. Neither is a historical uncertainty.
PIN_TOLERANCE_DEGREES = 5e-6
LENGTH_TOLERANCE_M = 0.01
_ID = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
_DIGEST = re.compile(r"[0-9a-f]{64}")
_MINUTE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:00(?:Z|\+00:00)")
# Plain addresses only, so the build and the browser read them the same way.
_ADDRESS = re.compile(r"https://[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?(?:/[A-Za-z0-9._~%+/-]*)?")
_VOLUME = re.compile(r"[A-Z]{4}[0-9]{8}_[0-9]{6}")
_KEY = re.compile(r"[A-Za-z0-9._-]+(?:/[A-Za-z0-9._-]+)*")
_SECOND = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z")
_MILLISECOND = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}\.[0-9]{3}Z")
_RETRIEVED = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}Z")
_UNREADABLE = re.compile("[\u0000-\u001f\u007f-\u009f\u200b-\u200f\u2028-\u202f\u2060\ud800-\udfff\ufeff]")
# Words that would turn an estimate into a finding. The museum's own words on a row or a pin may not use them.
# The pattern reads ASCII letters only, as the browser's does.
_CLAIMS_A_FINDING = re.compile(r"\b(?:observed|surveyed|measured)\b", re.IGNORECASE | re.ASCII)


def _readable(value, maximum=600):
    """Bounded text with no control characters and no characters outside the
    basic plane, which the two validators would count differently."""
    return (isinstance(value, str) and 1 <= len(value) <= maximum and value.strip() != ""
            and _UNREADABLE.search(value) is None and all(ord(character) < 0x10000 for character in value))


def _text(value, maximum=600):
    return _readable(value, maximum) and re.search("[A-Za-z]", value) is not None


def _number(value):
    try:
        return type(value) in (int, float) and math.isfinite(value)
    except OverflowError:
        return False


def _identity(value):
    return isinstance(value, str) and len(value) <= 64 and _ID.fullmatch(value) is not None


def _minute(value):
    if not isinstance(value, str) or not _MINUTE.fullmatch(value):
        raise ValueError("Survey anchor times need whole minute UTC")
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        raise ValueError("Survey anchor times need whole minute UTC") from None


def _fields(value, expected, label):
    if not isinstance(value, dict) or set(value) != expected:
        raise ValueError(f"Unexpected {label} fields, which need a schema review")


def _whole(value):
    """A count above zero that both validators read as the same whole number."""
    return _number(value) and 0 < value < 2 ** 53 and value == math.floor(value)


def _count(value):
    """A count of people that both validators read as the same whole number. It may be zero."""
    return _number(value) and 0 <= value < 2 ** 53 and value == math.floor(value)


def _place(value):
    return (isinstance(value, list) and len(value) == 2 and all(_number(v) for v in value)
            and -180 <= value[0] <= 180 and -90 <= value[1] <= 90)


def _instant(value, pattern):
    """The milliseconds since 1970 that a UTC text of one exact form names, or None for any other text."""
    if not isinstance(value, str) or not pattern.fullmatch(value) or value[:2] not in ("19", "20"):
        return None
    try:
        stamp = datetime.strptime(value[:19], "%Y-%m-%dT%H:%M:%S")
    except ValueError:
        return None
    return calendar.timegm(stamp.timetuple()) * 1000 + (int(value[20:23]) if pattern is _MILLISECOND else 0)


def _texts(value):
    """Every text a member holds, at any depth. The walk keeps a list of its own, so no depth of a member stops it."""
    waiting = [value]
    while waiting:
        item = waiting.pop()
        if isinstance(item, str):
            yield item
        elif isinstance(item, dict):
            waiting.extend(reversed(list(item.values())))
        elif isinstance(item, list):
            waiting.extend(reversed(item))


def _great_circle_m(first, second, radius):
    """The distance between two places on a sphere of a stated radius, in meters."""
    lon1, lat1, lon2, lat2 = (math.radians(value) for value in (*first, *second))
    half = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 2 * radius * math.asin(min(1.0, math.sqrt(half)))


def _reached(start, azimuth, distance, radius):
    """The place a stated distance from a start at a stated azimuth, on a sphere of a stated radius."""
    lon, lat, turn, arc = math.radians(start[0]), math.radians(start[1]), math.radians(azimuth), distance / radius
    latitude = math.asin(min(1.0, max(-1.0, math.sin(lat) * math.cos(arc) + math.cos(lat) * math.sin(arc) * math.cos(turn))))
    longitude = lon + math.atan2(math.sin(turn) * math.sin(arc) * math.cos(lat), math.cos(arc) - math.sin(lat) * math.sin(latitude))
    return [math.degrees(longitude), math.degrees(latitude)]


def _near(value, computed):
    """Whether a distance the package gives agrees with the same distance worked out again on a sphere."""
    return abs(value - computed) <= DISTANCE_SHARE * computed + DISTANCE_SLACK_M


def _file(value, expected, label):
    _fields(value, expected, label)
    if (not isinstance(value["key"], str) or len(value["key"]) > 200 or not _KEY.fullmatch(value["key"]) or not _whole(value["bytes"])
            or not isinstance(value["sha256"], str) or not _DIGEST.fullmatch(value["sha256"])):
        raise ValueError(f"A {label} needs its object key, its size and its SHA-256")


def position_at_distance(coordinates, cumulative, distance):
    """The point of the midline at a distance along it.

    Linear in longitude and latitude inside the segment that holds the
    distance. The distances come from the package and are never worked out
    again from the coordinates, so the build and the browser agree.
    """
    if not _number(distance) or not cumulative[0] <= distance <= cumulative[-1]:
        raise ValueError("Distance lies outside the midline")
    index = next(i for i in range(1, len(cumulative)) if cumulative[i] >= distance)
    before, after = coordinates[index - 1], coordinates[index]
    fraction = (distance - cumulative[index - 1]) / (cumulative[index] - cumulative[index - 1])
    return [before[0] + (after[0] - before[0]) * fraction, before[1] + (after[1] - before[1]) * fraction]


def distance_at(pins, seconds):
    """The marker's distance along the midline at a clock offset in seconds.

    `pins` are ordered (offset in seconds, distance in metres) pairs. Between
    two neighboring pins the distance is linear in time, which is one speed.
    At a pin's own second it is the pin's own distance, and rounding never
    carries it past the later pin.
    """
    if not _number(seconds) or not pins[0][0] <= seconds <= pins[-1][0]:
        raise ValueError("Time lies outside the survey anchors")
    index = next(i for i in range(1, len(pins)) if pins[i][0] >= seconds)
    (early, near), (late, far) = pins[index - 1], pins[index]
    if seconds >= late:
        return far
    return min(far, near + (far - near) * (seconds - early) / (late - early))


def _range(value, total):
    return (isinstance(value, list) and len(value) == 2 and all(_number(v) for v in value)
            and 0 <= value[0] <= value[1] <= total)


def _width(value):
    if value is None:
        return True
    if isinstance(value, list):
        return len(value) == 2 and all(_number(v) for v in value) and 0 < value[0] <= value[1]
    return _number(value) and value > 0


def validate_survey_anchors(config, bundle, start, end):
    """Check a version 3 or version 4 package before the shared player may open it.

    `validate_replay` has already checked the clock, the three feature roles,
    the provenance of each feature and the order of the timed points. In a
    version 4 package the radar points are no pins. They are set apart here
    and checked last, with the member `radar_track`.
    """
    event_id, geography = config["event_id"], config["geography_source"]
    radar = config["schema_version"] == 4
    if config["coverage"] != (RADAR_COVERAGE if radar else SURVEY_COVERAGE):
        raise ValueError("Unsupported coverage. Survey anchors admit one combination")
    for member in REFUSED_MEMBERS:
        if member in bundle:
            raise ValueError("A survey anchor replay registers no appearance, width or funnel estimate")
    sources = config["placement_sources"]
    if not isinstance(sources, list) or len(sources) > 32:
        raise ValueError("Survey anchors need a bounded list of placement sources")
    digests = set()
    for source in sources:
        _fields(source, {"url", "sha256"}, "placement source")
        if not isinstance(source["url"], str) or not _ADDRESS.fullmatch(source["url"]):
            raise ValueError("A placement source needs a plain HTTPS address")
        if (not isinstance(source["sha256"], str) or not _DIGEST.fullmatch(source["sha256"])
                or source["sha256"] in digests or source["sha256"] == geography["sha256"]):
            raise ValueError("Placement sources need distinct digests of their own")
        digests.add(source["sha256"])

    features = bundle["geometry"]["features"]
    outline = next(f for f in features if f["geometry"]["type"] == "Polygon")
    midline = next(f for f in features if f["geometry"]["type"] == "LineString")
    points = [f for f in features if f["geometry"]["type"] == "Point" and not (radar and f["properties"].get("role") == RADAR_ROLE)]
    _fields(outline["properties"], OUTLINE_FIELDS, "damage outline")
    if not _text(outline["properties"]["source_name"]):
        raise ValueError("The damage outline needs its source name")
    _fields(midline["properties"], MIDLINE_FIELDS, "outline midline")
    if not _text(midline["properties"]["derivation"], 2000):
        raise ValueError("The midline needs a statement of how it was computed")
    coordinates, cumulative = midline["geometry"]["coordinates"], midline["properties"]["cumulative_m"]
    if (not isinstance(cumulative, list) or len(cumulative) != len(coordinates)
            or not all(_number(value) for value in cumulative) or cumulative[0] != 0
            or any(later <= earlier for earlier, later in zip(cumulative, cumulative[1:]))):
        raise ValueError("Midline distances must start at zero and rise at every vertex")
    total = cumulative[-1]

    pins = {}
    track = []
    for point in points:
        properties = point["properties"]
        _fields(properties, PIN_FIELDS, "anchor position")
        if properties["basis"] != "estimate":
            raise ValueError("An anchor position is an estimate and must say so")
        if not _identity(properties["row"]) or properties["row"] in pins:
            raise ValueError("Each anchor position names one row of its own")
        if not _readable(properties["display_time"], 40) or _CLAIMS_A_FINDING.search(properties["display_time"]):
            raise ValueError("An anchor position needs a plain display label")
        along = properties["along_m"]
        if not _number(along) or not 0 <= along <= total or (track and along <= track[-1][1]):
            raise ValueError("Anchor distances must rise along the midline")
        expected = position_at_distance(coordinates, cumulative, along)
        if any(abs(have - want) > PIN_TOLERANCE_DEGREES
               for have, want in zip(point["geometry"]["coordinates"], expected)):
            raise ValueError("An anchor position does not lie on the midline at its own distance")
        stamp = _minute(properties["utc"])
        track.append(((stamp - start).total_seconds(), along))
        pins[properties["row"]] = (stamp, along)
    if track[0][1] != 0 or track[-1][1] != total:
        raise ValueError("The midline must run from the first anchor position to the last")

    member = bundle.get("anchor_rows")
    _fields(member, {"event", "rows", "legs"}, "anchor rows")
    rows = member["rows"]
    if member["event"] != event_id or not isinstance(rows, list) or not 2 <= len(rows) <= 64:
        raise ValueError("Anchor rows belong to a different event or are not a bounded list")
    seen, previous, order = {}, None, []
    for row in rows:
        _fields(row, ROW_FIELDS, "anchor row")
        if not _identity(row["id"]) or row["id"] in seen:
            raise ValueError("Anchor rows need distinct identities")
        if row["basis"] != "estimate":
            raise ValueError("An anchor row is an estimate and must say so")
        if not (_text(row["label"], 40) and _text(row["place_as_printed"]) and _readable(row["time_as_printed"], 40)
                and _text(row["locator"]) and _text(row["reference"])):
            raise ValueError("An anchor row needs its printed place and time, a locator and a reference")
        if _CLAIMS_A_FINDING.search(row["label"]) or _CLAIMS_A_FINDING.search(row["reference"]):
            raise ValueError("An anchor row may not call its position observed, surveyed or measured")
        stamp = _minute(row["utc"])
        if not start <= stamp <= end or (previous is not None and stamp < previous):
            raise ValueError("Anchor rows must be ordered within the replay clock")
        previous = stamp
        if row["placement"] not in PLACEMENTS:
            raise ValueError("Unsupported anchor placement")
        placed = row["placed_from"]
        if not isinstance(placed, list) or not 1 <= len(placed) <= 8:
            raise ValueError("An anchor row names the files it was placed from")
        named = set()
        for item in placed:
            _fields(item, {"sha256", "feature"}, "placement reference")
            if not isinstance(item["sha256"], str) or (item["sha256"] != geography["sha256"]
                                                       and item["sha256"] not in digests):
                raise ValueError("A placement reference names a file the package does not declare")
            if not _text(item["feature"]):
                raise ValueError("A placement reference names the feature it used")
            if _CLAIMS_A_FINDING.search(item["feature"]):
                raise ValueError("An anchor row may not call its position observed, surveyed or measured")
            named.add(item["sha256"])
        if row["placement"] == "outline_tip":
            if named != {geography["sha256"]}:
                raise ValueError("An outline tip comes from the published outline alone")
        elif not named & digests:
            raise ValueError("A row placed from a reference line names the file that holds it")
        if row["range_m"] is not None and not _range(row["range_m"], total):
            raise ValueError("An anchor range must lie on the midline")
        if not _width(row["outline_width_m"]):
            raise ValueError("An outline width is a length or a least and a greatest length")
        if row["placement"] == "stretch":
            if row["along_m"] is not None or row["range_m"] is None or row["id"] in pins:
                raise ValueError("A stretch carries a range and no pinned position")
            held = distance_at(track, (stamp - start).total_seconds())
            if not row["range_m"][0] <= held <= row["range_m"][1]:
                raise ValueError("A stretch does not hold the marker at its printed time")
        else:
            if row["id"] not in pins or not _number(row["along_m"]) or pins[row["id"]] != (stamp, row["along_m"]):
                raise ValueError("A pinned row and its anchor position differ")
            if row["range_m"] is not None and not row["range_m"][0] <= row["along_m"] <= row["range_m"][1]:
                raise ValueError("A pinned row lies outside its own range")
            order.append(row["id"])
        seen[row["id"]] = row
    if order != [point["properties"]["row"] for point in points]:
        raise ValueError("Every anchor position needs its row, in the same order")

    legs = member["legs"]
    if not isinstance(legs, list) or len(legs) != len(order) - 1:
        raise ValueError("Each pair of neighboring anchor positions needs one leg")
    for leg, first, second in zip(legs, order, order[1:]):
        _fields(leg, LEG_FIELDS, "leg")
        if leg["from"] != first or leg["to"] != second:
            raise ValueError("Legs must join neighboring anchor positions in order")
        if leg["basis"] != "interpolation":
            raise ValueError("Movement between anchor positions is interpolation and must say so")
        if not _number(leg["length_m"]) or abs(leg["length_m"] - (pins[second][1] - pins[first][1])) > LENGTH_TOLERANCE_M:
            raise ValueError("A leg length differs from its anchor distances")

    notes = bundle.get("clock_notes")
    _fields(notes, {"event", "notes"}, "clock notes")
    if notes["event"] != event_id or not isinstance(notes["notes"], list) or len(notes["notes"]) > 32:
        raise ValueError("Clock notes belong to a different event or are not a bounded list")
    note_ids = set()
    for note in notes["notes"]:
        _fields(note, NOTE_FIELDS, "clock note")
        if not _identity(note["id"]) or note["id"] in note_ids or not _text(note["quantity"], 80):
            raise ValueError("Clock notes need distinct identities and a named quantity")
        note_ids.add(note["id"])
        if note["statement"] is not None and not _text(note["statement"]):
            raise ValueError("A clock note statement must be readable text or null")
        values = note["values"]
        least = {"source_conflict": 2, "source_statement": 1}.get(note["kind"]) if isinstance(note["kind"], str) else None
        if least is None or not isinstance(values, list) or not least <= len(values) <= 8:
            raise ValueError("A clock note gives every value, and a conflict has at least two")
        for value in values:
            _fields(value, {"value", "locator"}, "clock note value")
            if not _readable(value["value"]) or not _text(value["locator"]):
                raise ValueError("Each clock note value needs its locator")
        if note["kind"] == "source_conflict" and len({value["value"] for value in values}) != len(values):
            raise ValueError("A conflict lists values that differ")
        shown = note["shown"]
        when = shown.get("when") if isinstance(shown, dict) else None
        if when == "always":
            _fields(shown, {"when"}, "clock note display")
        elif when == "between_rows":
            _fields(shown, {"when", "from", "to"}, "clock note display")
            if (not isinstance(shown["from"], str) or not isinstance(shown["to"], str)
                    or shown["from"] not in pins or shown["to"] not in pins
                    or pins[shown["from"]][0] >= pins[shown["to"]][0]):
                raise ValueError("A clock note shown between rows names two pinned rows in order")
        elif when == "inside_stretch":
            _fields(shown, {"when", "row"}, "clock note display")
            if (not isinstance(shown["row"], str) or shown["row"] not in seen
                    or seen[shown["row"]]["placement"] != "stretch"):
                raise ValueError("A clock note shown inside a stretch names that stretch")
        else:
            raise ValueError("Unsupported clock note display")
    if "history" in bundle:
        validate_segment_history(bundle["history"], event_id, {stamp for stamp, _ in pins.values()})
    if radar:
        validate_radar_track(config, bundle)


def validate_segment_history(member, event_id, minutes):
    """Check the chapters of a version 3 or version 4 package and its counts of injured.

    `minutes` holds the printed minute of every pin. A chapter that begins at
    any other time is refused, because the marker would stand between two rows
    there and its place would be interpolated. Each count of injured is listed
    once.
    """
    _fields(member, HISTORY_FIELDS, "history")
    if member["schema"] != HISTORY_SCHEMA or member["event"] != event_id:
        raise ValueError("The history belongs to a different event or needs a schema review")
    source = member["source"]
    _fields(source, HISTORY_SOURCE_FIELDS, "history source")
    if (not _text(source["name"]) or not isinstance(source["url"], str) or not _ADDRESS.fullmatch(source["url"])
            or not isinstance(source["sha256"], str) or not _DIGEST.fullmatch(source["sha256"])):
        raise ValueError("The chapters need the name, the plain HTTPS address and the SHA-256 of their source")
    chapters = member["chapters"]
    if not isinstance(chapters, list) or not 1 <= len(chapters) <= 32:
        raise ValueError("A history needs a bounded list of chapters")
    seen, previous = set(), None
    for chapter in chapters:
        _fields(chapter, CHAPTER_FIELDS, "chapter")
        if not _identity(chapter["id"]) or chapter["id"] in seen:
            raise ValueError("Chapters need distinct identities")
        seen.add(chapter["id"])
        if not _text(chapter["title"], 80) or _CLAIMS_A_FINDING.search(chapter["title"]):
            raise ValueError("A chapter needs a plain title")
        if not (_readable(chapter["begins_as_printed"], 40) and _readable(chapter["ends_as_printed"], 40)
                and _text(chapter["place_as_printed"]) and _text(chapter["locator"])):
            raise ValueError("A chapter needs its printed times, its printed place and a locator")
        stamp = _minute(chapter["utc"])
        if stamp not in minutes:
            raise ValueError("A chapter begins on the printed minute of a pinned row")
        if previous is not None and stamp <= previous:
            raise ValueError("Chapters must be ordered and begin at different times")
        previous = stamp
        if not _count(chapter["killed"]) or not _count(chapter["injured"]):
            raise ValueError("A chapter gives its killed and its injured as whole numbers")
    counts = member["injured"]
    if not isinstance(counts, list) or not 1 <= len(counts) <= 8:
        raise ValueError("A history gives every count of injured in a bounded list")
    for item in counts:
        _fields(item, COUNT_FIELDS, "count of injured")
        if (not _count(item["count"]) or not _text(item["locator"]) or not isinstance(item["url"], str)
                or not _ADDRESS.fullmatch(item["url"])):
            raise ValueError("A count of injured needs a whole number, a locator and a plain HTTPS address")
    if len({item["count"] for item in counts}) != len(counts):
        raise ValueError("Counts of injured are listed once each")


def validate_radar_track(config, bundle):
    """Check the radar part of a version 4 package: its sources, the member `radar_track` and every radar point.

    Each entry of the member is one sweep. The checks work its result out
    again from the floor and the doubt rule of the method the member states.
    They hold the center of a sweep to its two gates, its beam sizes to
    their slant range and each radar point to the center of a placed sweep.
    They read no radar data, so they cannot show that the two gates are the
    ones the method takes.
    """
    sources = config["radar_sources"]
    _fields(sources, RADAR_SOURCE_FIELDS, "radar source")
    if not isinstance(sources["archive"], str) or not _ADDRESS.fullmatch(sources["archive"]):
        raise ValueError("The radar archive needs a plain HTTPS address")
    volumes = sources["volumes"]
    if not isinstance(volumes, list) or not 1 <= len(volumes) <= 64:
        raise ValueError("Radar sources need a bounded list of volumes")
    digests = set()
    for index, volume in enumerate(volumes):
        _file(volume, VOLUME_FIELDS, "radar volume")
        name = volume["name"]
        if (not isinstance(name, str) or not _VOLUME.fullmatch(name) or not volume["key"].endswith(f"/{name}.gz")
                or (index and name <= volumes[index - 1]["name"]) or volume["sha256"] in digests):
            raise ValueError("Radar volumes are named in order of time, each once, with a key that ends in its name")
        digests.add(volume["sha256"])
    _file(sources["radar_position"], FILE_FIELDS, "radar position file")

    member = bundle.get("radar_track")
    _fields(member, TRACK_FIELDS, "radar track")
    if member["event"] != config["event_id"]:
        raise ValueError("The radar track belongs to a different event")
    for text in _texts(member):
        if not _readable(text, 2000):
            raise ValueError("Every text of the radar track must be readable and bounded")
        if _CLAIMS_A_FINDING.search(text):
            raise ValueError("The radar track may not call anything observed, surveyed or measured")
    method = member["method"]
    _fields(method, METHOD_FIELDS, "radar method")
    if (any(not _number(value) or not 0 < value <= METHOD_LIMIT for value in method.values())
            or any(not _whole(method[field]) for field in METHOD_COUNTS)):
        raise ValueError("Every number of the radar method must be above zero and bounded, and a count is whole")
    if method["earth_radius_m"] < LEAST_EARTH_RADIUS_M:
        raise ValueError("The earth radius of the radar method must be a million meters or more")
    radar = member["radar"]
    _fields(radar, RADAR_FIELDS, "radar")
    _file(radar["source"], RADAR_FILE_FIELDS, "radar position file")
    if any(radar["source"][field] != sources["radar_position"][field] for field in sorted(FILE_FIELDS)):
        raise ValueError("The radar track and the manifest name different files for the position of the radar")
    station = [radar["longitude"], radar["latitude"]]
    if (not isinstance(radar["id"], str) or not re.fullmatch("[A-Z]{4}", radar["id"]) or not _place(station)
            or not _place([radar["source"]["stored_longitude"], radar["source"]["stored_latitude"]])
            or any(not _number(radar[field]) or abs(radar[field]) > SITE_LIMIT_M for field in ("site_above_sea_level_m", "feedhorn_above_ground_m"))
            or not isinstance(radar["source"]["retrieved"], str) or not _RETRIEVED.fullmatch(radar["source"]["retrieved"])
            or not _text(radar["assumption"])):
        raise ValueError("The radar needs its name, its position with the file it was read from and what the position assumes")
    if (abs(radar["latitude"] - radar["source"]["stored_latitude"]) > STORED_TOLERANCE_DEGREES
            or abs(radar["longitude"] - radar["source"]["stored_longitude"]) > STORED_TOLERANCE_DEGREES):
        raise ValueError("The position of the radar differs from the one its file stores")
    if any(not volume["name"].startswith(radar["id"]) for volume in volumes):
        raise ValueError("A radar volume is named for another radar")
    archive = member["archive"]
    _fields(archive, ARCHIVE_FIELDS, "radar archive")
    gaps, short = archive["gaps"], archive["short_files"]
    if not _text(archive["statement"], 2000):
        raise ValueError("The radar track carries the statement of its archive")
    if not isinstance(gaps, list) or not isinstance(short, list) or len(gaps) > 16 or len(short) > 16:
        raise ValueError("The gaps and the short files of the archive are bounded lists")
    for gap in gaps:
        _fields(gap, {"after", "before"}, "archive gap")
        if (not all(isinstance(gap[key], str) and _VOLUME.fullmatch(gap[key]) for key in ("after", "before"))
                or gap["after"] >= gap["before"]):
            raise ValueError("A gap of the archive lies between two volume names in order")
    for item in short:
        _fields(item, {"name", "radials"}, "short file")
        if not isinstance(item["name"], str) or not _VOLUME.fullmatch(item["name"]) or not _whole(item["radials"]):
            raise ValueError("A short file is given by its name and its count of radials")

    entries = member["entries"]
    if not isinstance(entries, list) or len(entries) != len(volumes):
        raise ValueError("The radar track gives one entry for every volume read, in order")
    floor, radius, results, placed = method["floor_ms"], method["earth_radius_m"], {}, {}
    for entry, volume in zip(entries, volumes):
        if not isinstance(entry, dict) or not ENTRY_FIELDS <= set(entry) <= ENTRY_FIELDS | {"center", "variants"}:
            raise ValueError("Unexpected radar entry fields, which need a schema review")
        if (entry["volume"] != volume["name"] or not _whole(entry["bytes"]) or entry["bytes"] != volume["bytes"]
                or entry["sha256"] != volume["sha256"]):
            raise ValueError("The radar track gives one entry for every volume read, in order")
        sweep = entry["sweep"]
        _fields(sweep, SWEEP_FIELDS, "radar sweep")
        start, end = _instant(sweep["start"], _MILLISECOND), _instant(sweep["end"], _MILLISECOND)
        if (start is None or end is None or start >= end or not _number(sweep["seam_azimuth"])
                or not 0 <= sweep["seam_azimuth"] < 360 or not _number(sweep["nyquist_ms"])
                or not LEAST_NYQUIST_MS <= sweep["nyquist_ms"] <= VELOCITY_LIMIT_MS):
            raise ValueError("A radar sweep needs its first and its last time in order, the azimuth of its seam and its Nyquist velocity")
        interval = 2 * sweep["nyquist_ms"]
        if not isinstance(entry["result"], str) or entry["result"] not in RADAR_RESULTS:
            raise ValueError("Unsupported radar result")
        results[entry["volume"]] = entry["result"]
        pair, times = entry["pair"], []
        if pair is not None:
            _fields(pair, PAIR_FIELDS, "radar pair")
            for gate in (pair["first"], pair["second"]):
                _fields(gate, GATE_FIELDS, "radar gate")
                if (any(not _number(gate[field]) or not 0 <= gate[field] < 360 for field in ("azimuth", "elevation"))
                        or not _number(gate["slant_range_m"]) or not 0 < gate["slant_range_m"] <= SLANT_LIMIT_M
                        or any(not _number(gate[field]) or abs(gate[field]) > VELOCITY_LIMIT_MS for field in ("stored_ms", "unfolded_ms"))):
                    raise ValueError("A radar gate needs its azimuth, its elevation, its slant range and its two velocities")
                # Unfolding moves a stored velocity by whole Nyquist intervals and by nothing else.
                moved = gate["unfolded_ms"] - gate["stored_ms"]
                if abs(moved - math.floor(moved / interval + 0.5) * interval) > VELOCITY_TOLERANCE_MS:
                    raise ValueError("The unfolded velocity of a gate differs from its stored one by other than whole Nyquist intervals")
                moment = _instant(gate["time"], _MILLISECOND)
                if moment is None or not start <= moment <= end:
                    raise ValueError("A radar gate lies outside the time of its sweep")
                times.append(moment)
            if times[1] < times[0]:
                raise ValueError("The two gates of a pair lie across the seam of their sweep")
            first, second = pair["first"], pair["second"]
            turn = math.radians(second["azimuth"] - first["azimuth"])
            across = math.sqrt(max(0.0, first["slant_range_m"] ** 2 + second["slant_range_m"] ** 2
                                   - 2 * first["slant_range_m"] * second["slant_range_m"] * math.cos(turn)))
            if not _number(pair["apart_m"]) or not 0 < pair["apart_m"] < method["pair_limit_m"]:
                raise ValueError("The two gates of a pair lie closer together than the pair limit of the method")
            if not _near(pair["apart_m"], across):
                raise ValueError("The distance between the two gates of a pair differs from their azimuths and slant ranges")
            if (not _number(pair["difference_ms"]) or pair["difference_ms"] <= 0
                    or abs(pair["difference_ms"] - (second["unfolded_ms"] - first["unfolded_ms"])) > VELOCITY_TOLERANCE_MS):
                raise ValueError("The velocity difference of a pair differs from its two gates")
        if pair is None or pair["difference_ms"] < floor:
            if entry["result"] != "not_placed" or set(entry) != ENTRY_FIELDS:
                raise ValueError("A sweep below the floor is not placed and has no center")
            continue
        if set(entry) != ENTRY_FIELDS | {"center", "variants"}:
            raise ValueError("A sweep above the floor needs its center and its three variants")
        center = entry["center"]
        _fields(center, CENTER_FIELDS, "radar center")
        if not _place(center["coordinates"]) or any(not _number(center[field]) or center[field] <= 0 for field in CENTER_LENGTHS):
            raise ValueError("A radar center needs its place, its height, both beam sizes and its range")
        if _instant(center["utc"], _SECOND) != (times[0] + times[1] + 1000) // 2000 * 1000:
            raise ValueError("The time of a radar center is halfway between its two gates, to the nearest second")
        reached = [_reached(station, gate["azimuth"], gate["slant_range_m"], radius) for gate in (first, second)]
        halfway = [(reached[0][0] + reached[1][0]) / 2, (reached[0][1] + reached[1][1]) / 2]
        if _great_circle_m(center["coordinates"], halfway, radius) > DISTANCE_SHARE * center["range_m"] + DISTANCE_SLACK_M:
            raise ValueError("A radar center lies away from the place halfway between its two gates")
        if not _near(center["range_m"], _great_circle_m(station, center["coordinates"], radius)):
            raise ValueError("The range of a radar center differs from its place and the place of the radar")
        slant = (first["slant_range_m"] + second["slant_range_m"]) / 2
        if (abs(center["beam_height_m"] - slant * math.radians(method["beam_degrees"])) > BEAM_TOLERANCE_M
                or abs(center["beam_width_m"] - slant * math.radians(method["effective_beam_degrees"])) > BEAM_TOLERANCE_M):
            raise ValueError("A beam size of a radar center differs from its slant range and the beam angle of the method")
        # The height of the beam center over an Earth of the radius of the method times its factor.
        swollen = method["earth_factor"] * radius
        lifted = math.sin(math.radians((first["elevation"] + second["elevation"]) / 2))
        height = math.sqrt(max(0.0, slant * slant + swollen * swollen + 2 * slant * swollen * lifted)) - swollen
        if abs(center["height_above_antenna_m"] - height) > BEAM_TOLERANCE_M:
            raise ValueError("The height of a radar center differs from its slant range and the elevation of its gates")
        variants = entry["variants"]
        if not isinstance(variants, list) or len(variants) != len(RADAR_VARIANTS):
            raise ValueError("A sweep above the floor needs its center and its three variants")
        doubt = False
        for variant, name in zip(variants, RADAR_VARIANTS):
            _fields(variant, VARIANT_FIELDS, "radar variant")
            if variant["name"] != name:
                raise ValueError("The variants of a sweep are the three of the method, in its order")
            if variant["coordinates"] is None:
                # A variant that finds no pair counts as one below the floor.
                if variant["away_m"] is not None or variant["difference_ms"] is not None:
                    raise ValueError("A variant with no pair has no distance and no velocity difference")
                doubt = True
                continue
            if (not _place(variant["coordinates"]) or not _number(variant["away_m"]) or variant["away_m"] < 0
                    or not _number(variant["difference_ms"]) or not 0 < variant["difference_ms"] <= 2 * VELOCITY_LIMIT_MS):
                raise ValueError("A variant needs its center, its distance from the center of the method and its velocity difference")
            if not _near(variant["away_m"], _great_circle_m(center["coordinates"], variant["coordinates"], radius)):
                raise ValueError("The distance of a variant differs from its center and the center of the method")
            doubt = doubt or variant["difference_ms"] < floor or variant["away_m"] > method["doubt_m"]
        if entry["result"] == "not_placed":
            raise ValueError("A sweep above the floor is placed or in doubt")
        if entry["result"] == "placed" and doubt:
            raise ValueError("A placed sweep is put in doubt by its own variants")
        if entry["result"] == "in_doubt" and not doubt:
            raise ValueError("A sweep in doubt needs a variant that puts it in doubt")
        if entry["result"] == "placed":
            placed[entry["volume"]] = (center, start, end)

    seen, previous = set(), None
    for point in bundle["geometry"]["features"]:
        properties = point["properties"]
        if point["geometry"]["type"] != "Point" or properties.get("role") != RADAR_ROLE:
            continue
        _fields(properties, RADAR_POINT_FIELDS, "radar point")
        if properties["basis"] != RADAR_BASIS:
            raise ValueError("A radar point is the middle of a radar signature and must say so")
        volume = properties["volume"]
        if not isinstance(volume, str) or volume not in results or volume in seen:
            raise ValueError("Each radar point names one sweep of the radar track, and no sweep twice")
        if results[volume] != "placed":
            raise ValueError("A radar point stands for a sweep that is in doubt or not placed")
        seen.add(volume)
        center, start, end = placed[volume]
        if any(not _number(properties[field]) or properties[field] <= 0 for field in CENTER_LENGTHS):
            raise ValueError("A radar point needs its height, both beam sizes and its range")
        moment = _instant(properties["utc"], _SECOND)
        if moment is None or not start // 1000 * 1000 <= moment <= -(-end // 1000) * 1000:
            raise ValueError("A radar point lies outside the time of its sweep")
        if (properties["utc"] != center["utc"] or not _place(point["geometry"]["coordinates"])
                or point["geometry"]["coordinates"] != center["coordinates"]
                or any(properties[field] != center[field] for field in CENTER_LENGTHS)):
            raise ValueError("A radar point and the center of its sweep differ")
        if previous is not None and moment <= previous:
            raise ValueError("Radar points must be ordered by time")
        previous = moment
    if seen != set(placed):
        raise ValueError("A placed sweep needs its radar point")
