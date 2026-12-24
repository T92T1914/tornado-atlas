"""Checks for version 3 of the replay manifest, which places times a survey printed on a published damage outline.

No source gives these positions. A pin is an estimate that a stated method
placed, and every position between two pins is interpolation. The package says
so on each pin, each row and each leg, and these checks refuse a package that
says anything else. They hold a package to its own declarations. They do not
show that a placement is right.
"""
from __future__ import annotations

import math
import re
from datetime import datetime

SURVEY_COVERAGE = {"positions": "survey_time_anchors",
                   "between_positions": "outline_midline_constant_speed",
                   "camera": "free_orbit", "appearance": "none"}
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
# Software tolerances. Neither is a historical uncertainty.
PIN_TOLERANCE_DEGREES = 5e-6
LENGTH_TOLERANCE_M = 0.01
_ID = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
_DIGEST = re.compile(r"[0-9a-f]{64}")
_MINUTE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:00(?:Z|\+00:00)")
# Plain addresses only, so the build and the browser read them the same way.
_ADDRESS = re.compile(r"https://[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?(?:/[A-Za-z0-9._~%+/-]*)?")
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
    """Check a version 3 package before the shared player may open it.

    `validate_replay` has already checked the clock, the three feature roles,
    the provenance of each feature and the order of the timed points.
    """
    event_id, geography = config["event_id"], config["geography_source"]
    if config["coverage"] != SURVEY_COVERAGE:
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
    points = [f for f in features if f["geometry"]["type"] == "Point"]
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
