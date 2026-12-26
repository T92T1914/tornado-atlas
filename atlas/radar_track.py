"""Keep the part of archived radar volumes that the couplet placement reads, and judge every sweep from it.

The repository keeps an extract of the radar volumes of the design note
`docs/bridge-creek-moore-radar-track.md` and not the volumes. For the lowest
Doppler sweep of each volume the extract holds the radials and gates of the
box around the published damage outline as the file gives them: the angles,
the times and the stored velocity bytes. `cut_extract` writes the extract
again from the volumes, after it has compared every one of them with the
size and the SHA-256 the seed lists. `read` gives the boxes of the kept
extract, and `judged` runs the method of `atlas/radar_couplet.py` on each of
them. `published` writes what a package carries of the result: the sources
its manifest names, a radar point for every placed sweep and the member
`radar_track`. Nothing here fetches a file.

A placed sweep gives the middle of a velocity signature in one sweep of one
radar, at the height of the beam there. It is not a position of a tornado.
"""
from __future__ import annotations

import datetime
import hashlib
import json
import re
from pathlib import Path
from typing import NamedTuple

from . import level2
from . import radar_couplet as rc

SEED_NAME = "radar-track.json"
RADIAL_FIELDS = ["azimuth", "elevation", "time", "velocity"]
# The numbers of the method that decide which radials and gates a box holds.
CUT_NUMBERS = ("earth_radius_m", "earth_factor", "turn_left_out_degrees", "margin_m", "box_radials", "box_gates")
# What the extract says of a whole sweep in numbers, besides its two counts of radials.
SWEEP_NUMBERS = ("seam_azimuth", "mean_elevation", "nyquist_ms", "velocity_resolution", "first_gate_m", "gate_m")
# What the seed lists of each volume, and the extract with it.
VOLUME_FIELDS = ("name", "key", "bytes", "sha256")
UTC = datetime.timezone.utc
STAMP = re.compile(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{3}Z")
SHA256 = re.compile(r"[0-9a-f]{64}")
VOLUME_NAME = re.compile(r"[A-Z]{4}\d{8}_\d{6}")
# How a package rounds what it gives of a sweep. A place is given to five decimals of a degree, which is about a meter
# and far less than the size of the beam. A length is given in whole meters and a velocity in hundredths, as the
# placement holds it.
PLACE_DECIMALS = 5
VELOCITY_DECIMALS = 2
CENTER_LENGTHS = ("height_above_antenna_m", "beam_height_m", "beam_width_m", "range_m")
RADAR_ROLE = "radar_couplet_center"
RADAR_BASIS = "radar_signature"
_PUBLISHED = {}


class Frame(NamedTuple):
    """The published outline a track is searched along.

    `plane` is the local plane of the package of the event, `ring` the main
    ring of the outline in longitudes and latitudes as published, and
    `sha256` the digest of the file the ring comes from.
    """

    plane: object
    ring: list
    sha256: str


class Kept(NamedTuple):
    """One volume of the extract: what the extract declares of the file, and the box of its sweep."""

    name: str
    key: str
    size: int
    sha256: str
    radials_kept: int
    radials_left_out: int
    box: rc.Box


class Track(NamedTuple):
    """The seed, the corridor it gives and the volumes of the kept extract, in the order the extract holds them."""

    seed: dict
    corridor: rc.Corridor
    volumes: tuple


def frame_of(placement):
    """The frame of a package placement, such as `atlas.bridge_creek_moore.Placement`."""
    return Frame(placement.plane, placement.ring, placement.config["geography_source"]["sha256"])


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def stamp(time):
    """A time of a radial as text, in UTC to the millisecond, which is as close as the file records it."""
    if time.tzinfo is None or time.utcoffset() or time.microsecond % 1000:
        raise ValueError("A time of the extract is in UTC and in whole milliseconds")
    return time.strftime("%Y-%m-%dT%H:%M:%S.") + f"{time.microsecond // 1000:03d}Z"


def moment(text):
    """The time a stamp names."""
    if not isinstance(text, str) or not STAMP.fullmatch(text):
        raise ValueError("A time of the extract has the form 1999-05-03T23:16:53.123Z")
    return datetime.datetime.strptime(text, "%Y-%m-%dT%H:%M:%S.%fZ").replace(tzinfo=UTC)


def method_of(seed):
    """The numbers of the method as the seed gives them."""
    numbers = seed["method"]
    if sorted(numbers) != sorted(rc.Method._fields):
        raise ValueError("The seed has to give every number of the method and no other")
    return rc.Method(**numbers)


def corridor_of(seed, frame):
    """The corridor of the seed along the outline of a frame."""
    radar = seed["radar"]
    return rc.Corridor(rc.Radar(radar["latitude"], radar["longitude"]), frame.plane, frame.ring, method_of(seed))


def cut_with(seed, frame):
    """What decides the radials and gates of a box. An extract cut with anything else is not read.

    That is the file of the outline, the ring taken from it, the origin of
    the local plane, the position of the radar, six numbers of the method
    and the step at which a sweep or a box is refused. The ring is named by
    the SHA-256 of its longitudes and latitudes written as JSON with no
    space.
    """
    radar = seed["radar"]
    ring = json.dumps([[longitude, latitude] for longitude, latitude in frame.ring], separators=(",", ":"))
    return {"outline_sha256": frame.sha256, "ring_sha256": hashlib.sha256(ring.encode("ascii")).hexdigest(),
            "plane_origin": {"longitude": frame.plane.longitude, "latitude": frame.plane.latitude},
            "radar": {"latitude": radar["latitude"], "longitude": radar["longitude"]},
            **{name: seed["method"][name] for name in CUT_NUMBERS},
            "refused_step_degrees": seed["extract"]["refused_step_degrees"]}


def listed(seed):
    """The volumes the seed lists, each with its name, its object key, its size and its SHA-256."""
    volumes, radar_id = seed["archive"]["volumes"], seed["radar"]["id"]
    for volume in volumes:
        if sorted(volume) != sorted(VOLUME_FIELDS):
            raise ValueError("The seed lists a volume by its name, its key, its size and its SHA-256")
        name, key, digest = volume["name"], volume["key"], volume["sha256"]
        if (not isinstance(name, str) or not VOLUME_NAME.fullmatch(name) or not name.startswith(radar_id)
                or not isinstance(key, str) or key.rsplit("/", 1)[-1] != f"{name}.gz"):
            raise ValueError("A volume of the seed is named for its radar and its key ends in its name")
        if not isinstance(digest, str) or not SHA256.fullmatch(digest) or type(volume["bytes"]) is not int or volume["bytes"] <= 0:
            raise ValueError(f"{name} needs a size and a SHA-256")
    names = [volume["name"] for volume in volumes]
    if not names or names != sorted(set(names)):
        raise ValueError("The seed lists each volume once, in order of time")
    return volumes


def neighbors(azimuths, limit):
    """Refuse radials of which two next to each other are the limit or more apart, in degrees.

    The placement reads two radials next to each other in the order of
    azimuth as neighbors in space, whatever the angle between them. A box
    with a radial missing would be read as if it had none missing, so a step
    that wide is refused.
    """
    for before, after in zip(azimuths, azimuths[1:]):
        if (after - before) % 360.0 >= limit:
            raise ValueError(f"Two radials next to each other are {(after - before) % 360.0:.2f} degrees apart, "
                             f"and a step of {limit} degrees or more is read as a missing radial")


def cut_volume(name, key, raw, corridor, limit):
    """The entry of one volume: what the lowest Doppler sweep holds in the box of the corridor.

    The sweep is refused when two radials recorded one after the other are
    the limit or more apart, wherever in the sweep they lie. The order of
    azimuth alone would not show a radial missing in front of the seam. The
    entry is then read as the reader reads it, so the cutter writes no entry
    that the reader refuses.
    """
    recorded = rc.lowest_doppler_sweep(level2.read_volume(raw))
    sweep = rc.order(recorded, corridor.pivot, corridor.method)
    neighbors([radial.azimuth for radial in recorded], limit)
    box = corridor.box(sweep)
    entry = {
        "name": name, "key": key, "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
        "sweep": {"radials_kept": len(sweep.radials), "radials_left_out": sweep.left_out, "seam_azimuth": box.seam_azimuth,
                  "mean_elevation": box.mean_elevation, "start": stamp(box.start), "end": stamp(box.end),
                  "nyquist_ms": box.nyquist, "velocity_resolution": box.resolution, "first_gate_m": box.first_gate_m,
                  "gate_m": box.gate_m},
        "box": {"first_radial": box.first_radial, "first_gate": box.first_gate, "radials": len(box.stored), "gates": len(box.stored[0])},
        "radials": [[azimuth, elevation, stamp(time), run.hex()]
                    for azimuth, elevation, time, run in zip(box.azimuths, box.elevations, box.times, box.stored)],
    }
    kept_of(entry, limit)
    return entry


def kept_of(entry, limit):
    """One entry of the extract as the placement reads it. An entry that does not hold what it declares is refused.

    `read` has compared its name, its key, its size and its SHA-256 with the seed before this.
    """
    name, key, sweep, place, rows = entry["name"], entry["key"], entry["sweep"], entry["box"], entry["radials"]
    if any(type(place[field]) is not int or not 0 <= place[field] < 1_000_000
           for field in ("first_radial", "first_gate", "radials", "gates")):
        raise ValueError(f"The box of {name} is placed by whole counts below a million")
    # A number that is not finite is not below a million either.
    if (any(type(sweep[field]) is not int or not 0 <= sweep[field] < 1_000_000 for field in ("radials_kept", "radials_left_out"))
            or any(type(sweep[field]) not in (int, float) or not abs(sweep[field]) < 1_000_000 for field in SWEEP_NUMBERS)):
        raise ValueError(f"The sweep of {name} is described by numbers below a million in size")
    if sweep["nyquist_ms"] <= 0 or sweep["gate_m"] <= 0 or sweep["velocity_resolution"] not in level2.VELOCITY_STEPS:
        raise ValueError(f"The sweep of {name} needs a Nyquist velocity and a gate length above zero and a known code for the "
                         "step of its velocities")
    if not 0.0 <= sweep["seam_azimuth"] < 360.0 or not 0.0 <= sweep["mean_elevation"] < 360.0:
        raise ValueError(f"The seam azimuth and the mean elevation of {name} are in degrees from 0 to 360")
    if (len(rows) != place["radials"] or not rows or place["gates"] < 1
            or place["first_radial"] + place["radials"] > sweep["radials_kept"]):
        raise ValueError(f"The box of {name} does not hold the radials it declares")
    if any(len(row) != len(RADIAL_FIELDS) for row in rows):
        raise ValueError(f"A radial of {name} holds something other than the four fields of the extract")
    try:
        stored = tuple(bytes.fromhex(row[3]) for row in rows)
    except (TypeError, ValueError) as error:
        raise ValueError(f"A radial of {name} holds velocity bytes that cannot be read") from error
    if any(len(run) != place["gates"] for run in stored):
        raise ValueError(f"A radial of {name} does not hold the gates its box declares")
    azimuths, elevations = tuple(row[0] for row in rows), tuple(row[1] for row in rows)
    if any(type(value) is not float or not 0.0 <= value < 360.0 for value in azimuths + elevations):
        raise ValueError(f"An angle of {name} is not in degrees from 0 to 360")
    start, end, times = moment(sweep["start"]), moment(sweep["end"]), tuple(moment(row[2]) for row in rows)
    if any(not start <= time <= end for time in times):
        raise ValueError(f"A radial of {name} lies outside the time of its sweep")
    neighbors(azimuths, limit)
    # A radial recorded before the one in front of it lies behind the seam. The angle alone cannot tell a seam from a
    # seam with a radial missing beside it. The two radials have to be the last and the first of the sweep, and the
    # sweep has to have come round far enough to leave a radial out.
    seams = [(before, after) for before, after in zip(times, times[1:]) if after < before]
    if seams and seams != [(end, start)]:
        raise ValueError(f"A seam in the box of {name} does not lie between the last and the first radial of its sweep")
    if seams and sweep["radials_left_out"] == 0:
        raise ValueError(f"The box of {name} holds the seam of a sweep that left no radial out, so the sweep is not known to "
                         "have come round to its first azimuth")
    box = rc.Box(azimuths=azimuths, elevations=elevations, times=times, stored=stored, first_radial=place["first_radial"],
                 first_gate=place["first_gate"], first_gate_m=sweep["first_gate_m"], gate_m=sweep["gate_m"],
                 nyquist=sweep["nyquist_ms"], resolution=sweep["velocity_resolution"], mean_elevation=sweep["mean_elevation"],
                 seam_azimuth=sweep["seam_azimuth"], start=start, end=end)
    return Kept(name=name, key=key, size=entry["bytes"], sha256=entry["sha256"], radials_kept=sweep["radials_kept"],
                radials_left_out=sweep["radials_left_out"], box=box)


def read(folder, frame):
    """The track of an exhibit folder as kept: the seed, its corridor and every box of the extract.

    The extract is refused when it was cut for another outline, another
    plane, another radar position, other numbers of the method or another
    step of refusal than the seed and the frame give, and when it holds
    other volumes or another statement than the seed.
    """
    folder = Path(folder)
    seed = read_json(folder / SEED_NAME)
    extract = read_json(folder / seed["extract"]["file"])
    if extract["event"] != seed["event"]:
        raise ValueError("The extract and the seed are of different events")
    if extract["radial_fields"] != RADIAL_FIELDS:
        raise ValueError("The extract does not give a radial by its azimuth, its elevation, its time and its velocity bytes")
    if extract["archive"] != seed["archive"]["source"]:
        raise ValueError("The extract and the seed name different archives")
    if extract["statement"] != seed["archive"]["statement"]:
        raise ValueError("The extract does not carry the statement of the seed")
    if extract["cut_with"] != cut_with(seed, frame):
        raise ValueError("The extract was cut with another outline, another plane, another radar position, other numbers "
                         "of the method or another step of refusal")
    declared = [{field: entry[field] for field in VOLUME_FIELDS} for entry in extract["volumes"]]
    # A size written as 2222162.0 equals the whole number, so its type is looked at too.
    if declared != listed(seed) or any(type(volume["bytes"]) is not int for volume in declared):
        raise ValueError("The extract does not hold the volumes the seed lists, in their order")
    limit = seed["extract"]["refused_step_degrees"]
    volumes = tuple(kept_of(entry, limit) for entry in extract["volumes"])
    return Track(seed=seed, corridor=corridor_of(seed, frame), volumes=volumes)


def judged(track):
    """Steps 6 to 13 of the method on every box of a track: each volume with the result of its sweep.

    A pair across the seam of its sweep stops this with a `SeamError`.
    """
    return [(volume, track.corridor.judge(volume.box)) for volume in track.volumes]


def second(time):
    """A time to the nearest second, as text in UTC. A half second goes up."""
    return (time + datetime.timedelta(milliseconds=500)).strftime("%Y-%m-%dT%H:%M:%SZ")


def sources_of(seed):
    """What a manifest names as the sources of a track: the bucket, every volume read and the file of the radar position."""
    position = seed["radar"]["source"]
    return {"archive": seed["archive"]["source"]["url"],
            "volumes": [{field: volume[field] for field in VOLUME_FIELDS} for volume in listed(seed)],
            "radar_position": {field: position[field] for field in ("key", "bytes", "sha256")}}


def gate_of(box, gate):
    """One gate of a pair as a package gives it, with the elevation of its radial.

    The slant range of a gate is a whole count of meters in the file. The
    radial of a gate is the one of the box with its azimuth and its time.
    """
    elevations = [elevation for azimuth, time, elevation in zip(box.azimuths, box.times, box.elevations)
                  if (azimuth, time) == (gate.azimuth, gate.time)]
    if len(elevations) != 1:
        raise ValueError("A gate of a pair lies on no radial of its box, or on more than one")
    slant = gate.slant_m
    return {"azimuth": gate.azimuth, "elevation": elevations[0], "slant_range_m": int(slant) if slant == int(slant) else slant,
            "time": stamp(gate.time), "stored_ms": round(gate.stored, VELOCITY_DECIMALS),
            "unfolded_ms": round(gate.unfolded, VELOCITY_DECIMALS)}


def place_of(placement):
    return [round(placement.longitude, PLACE_DECIMALS), round(placement.latitude, PLACE_DECIMALS)]


def meters_of(distance, limit, side, label):
    """A distance in whole meters, as a package gives it.

    The method compares a distance with its limit before rounding, and the
    checks of a package compare it after. Where rounding carries a distance
    onto its limit or across it the two would disagree, so the build stops.
    `side` is the side of the limit the method asks about, "below" or "above".
    """
    whole = round(distance)
    asked = (lambda value: value < limit) if side == "below" else (lambda value: value > limit)
    if asked(distance) != asked(whole):
        raise ValueError(f"The {label} rounds onto a limit of the method, and a package in whole meters cannot carry it")
    return whole


def entry_of(volume, judgement, method):
    """One sweep as the member `radar_track` gives it, with the two gates, the result and, above the floor, the center and the variants.

    `method` holds the numbers of the method, as the seed gives them.
    """
    box, own = volume.box, judgement.placement
    entry = {"volume": volume.name, "bytes": volume.size, "sha256": volume.sha256,
             "sweep": {"start": stamp(box.start), "end": stamp(box.end), "seam_azimuth": box.seam_azimuth, "nyquist_ms": box.nyquist},
             "pair": None if own is None else {"first": gate_of(box, own.first), "second": gate_of(box, own.second),
                                              "apart_m": meters_of(own.apart_m, method["pair_limit_m"], "below", "distance between the two gates of a pair"),
                                              "difference_ms": round(own.difference, VELOCITY_DECIMALS)},
             "result": judgement.result}
    if judgement.result != rc.NOT_PLACED:
        entry["center"] = {"coordinates": place_of(own), "utc": second(own.time), "height_above_antenna_m": round(own.height_m),
                           "beam_height_m": round(own.beam_height_m), "beam_width_m": round(own.beam_width_m),
                           "range_m": round(own.range_m)}
        entry["variants"] = [{"name": variant.name, "coordinates": None if other is None else place_of(other),
                              "away_m": None if other is None else meters_of(variant.away_m, method["doubt_m"], "above", "distance of a variant"),
                              "difference_ms": None if other is None else round(other.difference, VELOCITY_DECIMALS)}
                             for variant in judgement.variants for other in (variant.placement,)]
    return entry


def point_of(entry):
    """The radar point of a placed sweep. It carries the numbers of the center of its entry and no text of its own."""
    center = entry["center"]
    return {"type": "Feature",
            "properties": {"role": RADAR_ROLE, "volume": entry["volume"], "utc": center["utc"],
                           **{field: center[field] for field in CENTER_LENGTHS}, "basis": RADAR_BASIS},
            "geometry": {"type": "Point", "coordinates": list(center["coordinates"])}}


def published(track, results):
    """The radar part of a package: the sources of its manifest, its radar points and its member `radar_track`.

    `results` is what `judged` gives for the track. A sweep in doubt and a
    sweep that is not placed have an entry and no point.
    """
    seed = track.seed
    archive = seed["archive"]
    entries = [entry_of(volume, judgement, seed["method"]) for volume, judgement in results]
    member = {"event": seed["event"], "method": dict(seed["method"]),
              "radar": {key: value for key, value in seed["radar"].items() if key != "precision"},
              "archive": {"statement": archive["package_statement"], "gaps": archive["gaps"], "short_files": archive["short_files"]},
              "entries": entries}
    return sources_of(seed), [point_of(entry) for entry in entries if entry["result"] == rc.PLACED], member


def published_of(folder, frame):
    """The radar part of the package of an exhibit folder, as `published` gives it.

    The method takes seconds on 20 sweeps, so the result is kept for as long
    as the seed, the extract and what the extract was cut with stay the
    same. Each call gives a copy of its own.
    """
    folder = Path(folder)
    seed_raw = (folder / SEED_NAME).read_bytes()
    seed = json.loads(seed_raw.decode("utf-8"))
    extract_raw = (folder / seed["extract"]["file"]).read_bytes()
    key = (hashlib.sha256(seed_raw).hexdigest(), hashlib.sha256(extract_raw).hexdigest(),
           json.dumps(cut_with(seed, frame), sort_keys=True))
    if key not in _PUBLISHED:
        track = read(folder, frame)
        _PUBLISHED[key] = json.dumps(published(track, judged(track)))
    return json.loads(_PUBLISHED[key])


def dump_extract(document):
    """The extract as text, one line for each radial."""
    lines = ["{"]
    lines.extend(f" {json.dumps(key)}: {json.dumps(value)}," for key, value in document.items() if key != "volumes")
    lines.append(' "volumes": [')
    for index, volume in enumerate(document["volumes"]):
        head = {key: value for key, value in volume.items() if key != "radials"}
        lines.append("  {" + json.dumps(head)[1:-1] + ', "radials": [')
        lines.extend("   " + json.dumps(row, separators=(",", ":")) + ("," if place + 1 < len(volume["radials"]) else "")
                     for place, row in enumerate(volume["radials"]))
        lines.append("  ]}" + ("," if index + 1 < len(document["volumes"]) else ""))
    lines += [" ]", "}"]
    return "\n".join(lines) + "\n"


def extract_of(seed, frame, volumes):
    """The extract of volumes given as their name, their key and the bytes of their file."""
    corridor, limit = corridor_of(seed, frame), seed["extract"]["refused_step_degrees"]
    return {"event": seed["event"], "statement": seed["archive"]["statement"], "archive": seed["archive"]["source"],
            "cut_with": cut_with(seed, frame), "radial_fields": RADIAL_FIELDS,
            "volumes": [cut_volume(name, key, raw, corridor, limit) for name, key, raw in volumes]}


def cut_extract(folder, frame, directory):
    """Write the extract of an exhibit folder again from the volumes in a directory.

    Every volume is compared with the size and the SHA-256 the seed lists
    before any of them is read as a volume. Nothing is written when one
    differs or is missing.
    """
    folder = Path(folder)
    seed = read_json(folder / SEED_NAME)
    volumes = []
    for entry in listed(seed):
        name = f"{entry['name']}.gz"
        try:
            raw = (Path(directory) / name).read_bytes()
        except OSError as error:
            raise ValueError(f"{name} could not be read. Nothing was written.") from error
        if (len(raw), hashlib.sha256(raw).hexdigest()) != (entry["bytes"], entry["sha256"]):
            raise ValueError(f"{name} differs from the volume the seed lists. Nothing was written.")
        volumes.append((entry["name"], entry["key"], raw))
    document = extract_of(seed, frame, volumes)
    (folder / seed["extract"]["file"]).write_bytes(dump_extract(document).encode("utf-8"))
    return document


def main():
    import argparse
    from .bridge_creek_moore import FOLDER, Placement
    parser = argparse.ArgumentParser(description="Run the method of the radar track on every sweep of the Bridge Creek and Moore "
                                                 "extract, after cutting the extract again when a directory of volumes is given")
    parser.add_argument("--volumes", type=Path, help="Directory that holds the archived volumes. Writes the extract again from them.")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    frame = frame_of(Placement(root))
    if args.volumes:
        cut_extract(root / FOLDER, frame, args.volumes)
    for volume, judgement in judged(read(root / FOLDER, frame)):
        own = judgement.placement
        print(json.dumps([volume.name, judgement.result, None if own is None else own.time.isoformat(),
                          None if own is None else own.difference]))


if __name__ == "__main__":
    main()
