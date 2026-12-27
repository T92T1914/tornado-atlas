"""Build the Bridge Creek and Moore replay bundle from the times its damage survey printed.

The NWS publishes a damage polygon for the tornado it labels A9. Speheger,
Doswell and Stumpf (2002) print times at named places. Their tables give no
coordinates for a time, and the center line their figures draw has not been
traced. This build computes a midline of the main ring of the polygon and
places each printed time on it by the rules of
`docs/bridge-creek-moore-survey-anchors.md`. Every pin it writes is an
estimate, and every leg between two pins is interpolation.

It reads the retained KML, an extract of the Census files that hold the named
lines, the rows as printed and the chapters by county segment. It fetches
nothing.
"""
from __future__ import annotations

import hashlib
import io
import json
import re
from pathlib import Path
from xml.etree import ElementTree

from . import radar_track
from .event_package import validate_replay
from .outline_midline import Midline, Outline, Plane, inside, line_to_lines, shared_border, union_boundary
from .shapefile import read_layer
from .survey_anchors import position_at_distance

EVENT = "bridge-creek-moore-1999"
FOLDER = Path("exhibits") / EVENT
KML_NAME = "19990503_overview_filled.kml"
KML_NAMESPACE = {"k": "http://www.opengis.net/kml/2.2"}
CENSUS_BASE = "https://www2.census.gov/geo/tiger/TIGER2010/"
# What the extract keeps from each Census file. A county keeps the runs of its
# first ring near the outline, an area keeps every ring, and a road keeps every
# line of the matching names that has a vertex near the outline.
SELECTION = (
    ("COUNTY/2000/tl_2010_40_county00.zip", "Oklahoma counties as drawn for the 2000 Census", (
        ("county-grady", "runs", "NAME00", "Grady"), ("county-mcclain", "runs", "NAME00", "McClain"),
        ("county-cleveland", "runs", "NAME00", "Cleveland"), ("county-oklahoma", "runs", "NAME00", "Oklahoma"))),
    ("PLACE/2000/tl_2010_40_place00.zip", "Oklahoma places as drawn for the 2000 Census", (
        ("place-amber", "rings", "NAME00", "Amber"), ("place-moore", "rings", "NAME00", "Moore"),
        ("place-del-city", "rings", "NAME00", "Del City"))),
    ("PLACE/2010/tl_2010_40_place10.zip", "Oklahoma places as drawn for the 2010 Census", (
        ("place-bridge-creek", "rings", "NAME10", "Bridge Creek"),)),
    ("ROADS/tl_2010_40087_roads.zip", "McClain County roads", (
        ("road-interstate-44", "lines", "FULLNAME", r"(S )?I- ?44( Hwy)?"), ("road-state-highway-76", "lines", "FULLNAME", r"State Hwy 76"),
        ("road-state-highway-37", "lines", "FULLNAME", r"State Hwy 37"))),
    ("ROADS/tl_2010_40027_roads.zip", "Cleveland County roads", (
        ("road-interstate-35", "lines", "FULLNAME", r"I- ?35"), ("road-shields-boulevard", "lines", "FULLNAME", r"([NS] )?Shields Blvd"),
        ("road-eastern-avenue", "lines", "FULLNAME", r"[NS] Eastern Ave"))),
    ("ROADS/tl_2010_40109_roads.zip", "Oklahoma County roads", (
        ("road-se-29th-street", "lines", "FULLNAME", r"SE 29th St"), ("road-sooner-road", "lines", "FULLNAME", r"[NS] Sooner Rd"),
        ("road-se-44th-street", "lines", "FULLNAME", r"SE 44th St"))),
    ("MIL/tl_2010_us_mil.zip", "Military installations", (("base-tinker", "rings", "FULLNAME", "Tinker AFB"),)),
)
KEPT_ATTRIBUTES = ("NAME00", "NAMELSAD00", "COUNTYFP00", "PLACEFP00", "ALAND00", "AWATER00", "NAME10", "NAMELSAD10", "PLACEFP10",
                   "ALAND10", "AWATER10", "FULLNAME", "AREAID")
WINDOW_MARGIN_M = 3000.0
TOUCH_LIMIT_M = 1.0
TRADEMARK = ("An extract of seven files of the 2010 TIGER/Line\u00ae Shapefiles. The Census Bureau suggests this citation for the files: "
             "2010 TIGER/Line Shapefiles [machine-readable data files]/ prepared by the U.S. Census Bureau, 2012. "
             "TIGER\u00ae and TIGER/Line\u00ae are registered trademarks of the Census Bureau, used here only to say where the data comes from. "
             "The Census Bureau makes no warranty of the accuracy of the data. The boundary information is for statistical data "
             "collection and tabulation purposes only, and the lines are not legal land descriptions.")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def published_rings(raw, placemark):
    """Every ring of one placemark of the NWS file, as published, with the placemark's description.

    The placemark is the one whose description gives the identifier.
    """
    document = ElementTree.fromstring(raw)
    marks = [mark for mark in document.iterfind(".//k:Placemark", KML_NAMESPACE)
             if re.search(rf"<b>ID:</b>\s*<i>{re.escape(placemark)}</i>", mark.findtext("k:description", "", KML_NAMESPACE))]
    if len(marks) != 1:
        raise ValueError("Expected one placemark with the identifier")
    rings = []
    for node in marks[0].iterfind(".//k:coordinates", KML_NAMESPACE):
        ring = [[float(value) for value in token.split(",")[:2]] for token in (node.text or "").split()]
        if len(ring) < 4 or ring[0] != ring[-1] or any(not (-180 <= lon <= 180 and -90 <= lat <= 90) for lon, lat in ring):
            raise ValueError("Expected closed rings of longitude and latitude")
        rings.append(ring)
    return rings, marks[0].findtext("k:description", "", KML_NAMESPACE)


def published_ring(raw, placemark):
    """The main ring of a placemark, which is the ring with the most coordinate tuples."""
    rings, description = published_rings(raw, placemark)
    return max(rings, key=len), description


def ring_area(ring):
    """The area a closed ring of plane points bounds."""
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, ring[1:]))) / 2


def window_of(ring, plane):
    """The box of longitude and latitude within the margin of the outline."""
    east, north = WINDOW_MARGIN_M / plane.east, WINDOW_MARGIN_M / plane.north
    return {"west": min(p[0] for p in ring) - east, "south": min(p[1] for p in ring) - north,
            "east": max(p[0] for p in ring) + east, "north": max(p[1] for p in ring) + north}


def runs_near(ring, box):
    """The runs of a ring whose segments have an end inside the box."""
    def near(point):
        return box["west"] <= point[0] <= box["east"] and box["south"] <= point[1] <= box["north"]
    runs, current = [], None
    for a, b in zip(ring, ring[1:]):
        if near(a) or near(b):
            if current is not None and current[-1] == a:
                current.append(b)
            else:
                current = [a, b]
                runs.append(current)
        else:
            current = None
    return runs


def extract_references(directory, ring, plane, retrieved):
    """Cut the Census files in a directory down to the features the placement reads.

    Coordinates stay exactly as each file holds them. The result names every
    file with its address, size and SHA-256.
    """
    box = window_of(ring, plane)
    files = []
    for relative, holds, wanted in SELECTION:
        name = relative.rsplit("/", 1)[1]
        raw = (Path(directory) / name).read_bytes()
        layer = read_layer(io.BytesIO(raw))
        features = []
        for identity, shape, field, value in wanted:
            if shape == "lines":
                rows = [(row, [part for part in record if len(part) > 1 and any(
                    box["west"] <= p[0] <= box["east"] and box["south"] <= p[1] <= box["north"] for p in part)])
                        for row, record in layer if re.fullmatch(value, row.get(field, ""))]
                rows = [(row, kept) for row, kept in rows if kept]
                parts = [[list(point) for point in part] for _, kept in rows for part in kept]
                attributes = {"FULLNAME": sorted({row["FULLNAME"] for row, _ in rows}), "LINEARID": sorted(row["LINEARID"] for row, _ in rows),
                              "pattern": value}
            else:
                rows = [(row, parts) for row, parts in layer if row.get(field) == value]
                if len(rows) != 1:
                    raise ValueError(f"Expected one record for {value}")
                row, record = rows[0]
                rings = [record[0]] if shape == "runs" else record
                parts = [[list(point) for point in run] for part in rings for run in (runs_near(part, box) if shape == "runs" else [part])]
                attributes = {key: row[key] for key in KEPT_ATTRIBUTES if row.get(key)}
            if not parts:
                raise ValueError(f"No geometry near the outline for {identity}")
            features.append({"id": identity, "shape": shape, "attributes": attributes, "parts": parts})
        files.append({"name": name, "url": CENSUS_BASE + relative, "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw),
                      "holds": holds, "features": features})
    return {"event": EVENT, "statement": TRADEMARK, "retrieved": retrieved, "window": {"margin_m": WINDOW_MARGIN_M, **box}, "files": files}


def cut_extract(root, directory, retrieved=None):
    """Write the reference extract again from the Census files in a directory.

    Every file is compared with the placement sources the seed declares
    before any of them is read as a layer. Nothing is written when one
    differs.
    """
    folder = Path(root) / FOLDER
    config = read_json(folder / "replay.json")
    kml = (folder / KML_NAME).read_bytes()
    if hashlib.sha256(kml).hexdigest() != config["geography_source"]["sha256"]:
        raise ValueError("The outline file differs from its declared source. Nothing was written.")
    declared = {source["url"]: source["sha256"] for source in config["placement_sources"]}
    for relative, _, _ in SELECTION:
        name = relative.rsplit("/", 1)[1]
        if hashlib.sha256((Path(directory) / name).read_bytes()).hexdigest() != declared.get(CENSUS_BASE + relative):
            raise ValueError(f"{name} differs from the declared placement source. Nothing was written.")
    seed = read_json(folder / "anchors.json")
    plane = Plane(seed["method"]["plane_origin"]["longitude"], seed["method"]["plane_origin"]["latitude"])
    ring, _ = published_ring(kml, seed["method"]["placemark"])
    extract = extract_references(directory, ring, plane, retrieved or read_json(folder / "reference-lines.json")["retrieved"])
    # The cutter hashes the bytes it reads as a layer, so the extract is compared once more before it is written.
    if {entry["url"]: entry["sha256"] for entry in extract["files"]} != declared:
        raise ValueError("A file changed while it was read. Nothing was written.")
    (folder / "reference-lines.json").write_bytes(dump_references(extract).encode("utf-8"))
    return extract


def dump_references(document):
    """The extract as text, one line for each part."""
    lines = ["{", f' "event": {json.dumps(document["event"])},', f' "statement": {json.dumps(document["statement"])},',
             f' "retrieved": {json.dumps(document["retrieved"])},', f' "window": {json.dumps(document["window"])},', ' "files": [']
    for file_index, entry in enumerate(document["files"]):
        head = {key: value for key, value in entry.items() if key != "features"}
        lines.append("  {" + json.dumps(head)[1:-1] + ', "features": [')
        for feature_index, feature in enumerate(entry["features"]):
            head = {key: value for key, value in feature.items() if key != "parts"}
            lines.append("   {" + json.dumps(head)[1:-1] + ', "parts": [')
            lines.extend("    " + json.dumps(part, separators=(",", ":")) + ("," if index + 1 < len(feature["parts"]) else "")
                         for index, part in enumerate(feature["parts"]))
            lines.append("   ]}" + ("," if feature_index + 1 < len(entry["features"]) else ""))
        lines.append("  ]}" + ("," if file_index + 1 < len(document["files"]) else ""))
    lines += [" ]", "}"]
    return "\n".join(lines) + "\n"


def display_time(utc, clock):
    """A printed minute as a label of the display clock the seed states, such as 6:26 PM CDT."""
    hour, minute = (int(utc[11:13]) + clock["utc_offset_hours"]) % 24, utc[14:16]
    return f"{(hour - 1) % 12 + 1}:{minute} {'AM' if hour < 12 else 'PM'} {clock['label']}"


class Placement:
    """The outline, its midline and the reference features, in one local plane."""

    def __init__(self, root):
        folder = self.folder = Path(root) / FOLDER
        self.config = read_json(folder / "replay.json")
        self.seed = read_json(folder / "anchors.json")
        self.notes = read_json(folder / "clock-notes.json")
        self.history = read_json(folder / "history.json")
        self.references = read_json(folder / "reference-lines.json")
        self.kml = (folder / KML_NAME).read_bytes()
        geography = self.config["geography_source"]
        if hashlib.sha256(self.kml).hexdigest() != geography["sha256"]:
            raise ValueError("The retained KML differs from the declared geography source")
        declared = [(source["url"], source["sha256"]) for source in self.config["placement_sources"]]
        if declared != [(entry["url"], entry["sha256"]) for entry in self.references["files"]]:
            raise ValueError("The reference extract and the declared placement sources differ")
        method = self.seed["method"]
        self.plane = Plane(method["plane_origin"]["longitude"], method["plane_origin"]["latitude"])
        rings, self.description = published_rings(self.kml, method["placemark"])
        self.ring = max(rings, key=len)
        self.other_rings = [ring for ring in rings if ring is not self.ring]
        line = method["midline"]
        self.outline = Outline(self.plane.line(self.ring), line["reach_m"])
        self.midline = Midline(self.outline, self.outline.midline(line["points"], line["window"], line["last_window"], line["passes"]))
        self.features, self.digests = {}, {}
        for entry in self.references["files"]:
            for feature in entry["features"]:
                self.features[feature["id"]] = [self.plane.line(part) for part in feature["parts"]]
                self.digests[feature["id"]] = entry["sha256"]

    def pieces(self, rule):
        """The pieces inside the outline of the boundary or the county line a rule names."""
        if rule["kind"] == "county_line":
            lines = shared_border(self.features[rule["of"]], self.features[rule["with"]], self.seed["method"]["shared_border_limit_m"])
        else:
            lines = union_boundary(self.features[rule["area"]])
        pieces = self.midline.pieces(lines)
        if len(pieces) != rule["pieces"]:
            raise ValueError(f"Expected {rule['pieces']} pieces inside the outline and found {len(pieces)}")
        if "touched_by" in rule:
            # The piece the named road touches. One piece has to touch it and no other may.
            apart = sorted((line_to_lines(piece["line"], self.features[rule["touched_by"]]), index) for index, piece in enumerate(pieces))
            if apart[0][0] > TOUCH_LIMIT_M or (len(apart) > 1 and apart[1][0] <= TOUCH_LIMIT_M):
                raise ValueError("Expected the named road to touch one piece and no other")
            return pieces[apart[0][1]]
        return pieces[rule["piece"]]

    def enclosed(self, rule):
        """The runs of the midline that the outer limit of an area encloses.

        The outer limit is the ring with the greatest area. Every other ring
        of the feature has to lie inside it. Those rings are parts the area
        leaves out, and this rule counts them in.
        """
        rings = self.features[rule["area"]]
        if len(rings) != rule["rings"]:
            raise ValueError(f"Expected {rule['rings']} rings and found {len(rings)}")
        outer = max(rings, key=ring_area)
        # Only the vertices are tried, and a vertex on the outer ring itself may count either way.
        if any(not inside(outer, *point) for ring in rings if ring is not outer for point in ring):
            raise ValueError("Expected every other ring inside the outer limit")
        return self.midline.runs_inside([outer])

    def place(self, row):
        """Where a rule puts a row, as a distance along the midline, a range, a width and what the reference is."""
        rule, midline = row["rule"], self.midline
        if rule["kind"] == "tip":
            return {"along_m": 0.0 if rule["tip"] == "first" else midline.length, "range_m": None, "width_m": None}
        if rule["kind"] in ("county_line", "boundary"):
            piece = self.pieces(rule)
            if row["placement"] == "stretch":
                widths = midline.widths(*piece["range_m"])
                return {"along_m": None, "range_m": piece["range_m"], "width_m": [min(widths), max(widths)]}
            return {"along_m": piece["along_m"], "range_m": piece["range_m"], "width_m": midline.width_at(piece["along_m"]),
                    "piece_m": piece["length_m"], "middle_from_midline_m": piece["middle_from_midline_m"]}
        if rule["kind"] == "junction":
            found = midline.meeting(*(self.features[road] for road in rule["roads"]))
            if found is None:
                raise ValueError("The two roads do not meet in the extract")
            along, off = midline.project(found[0])
            return {"along_m": along, "range_m": None, "width_m": midline.width_at(along), "reference_from_midline_m": off,
                    "reference": self.plane.to_ll(*found[0])}
        if rule["kind"] == "inside_outer_limit":
            runs = self.enclosed(rule)
            if len(runs) != rule["runs"]:
                raise ValueError(f"Expected {rule['runs']} runs of the midline inside the area and found {len(runs)}")
            low, high = max(runs, key=lambda run: run[1] - run[0])
            widths = midline.widths(low, high)
            return {"along_m": None, "range_m": [low, high], "width_m": [min(widths), max(widths)], "runs": len(runs)}
        raise ValueError("Unsupported placement rule")

    def bundle(self):
        config, geography, midline = self.config, self.config["geography_source"], self.midline
        own = {"source_url": geography["url"], "source_sha256": geography["sha256"]}
        coordinates = [[round(value, 7) for value in self.plane.to_ll(*point)] for point in midline.line]
        cumulative = [round(value, 3) for value in midline.cumulative]
        features = [
            {"type": "Feature", "properties": {"role": "published_damage_outline", "source_name": self.seed["outline_name"], **own},
             "geometry": {"type": "Polygon", "coordinates": [self.ring]}},
            {"type": "Feature", "properties": {"role": "derived_outline_midline", **own, "derivation": self.seed["method"]["derivation"],
                                               "cumulative_m": cumulative},
             "geometry": {"type": "LineString", "coordinates": coordinates}},
        ]
        rows, pinned = [], []
        for row in self.seed["rows"]:
            placed = self.place(row)
            along = None if placed["along_m"] is None else min(cumulative[-1], round(placed["along_m"], 3))
            reference = row["reference"]
            if "reference_from_midline_m" in placed:
                reference += f", {round(placed['reference_from_midline_m']):,} m from the midline"
            placed_from = [{"sha256": geography["sha256"], "feature": self.seed["outline_feature"]}]
            for item in row["placed_from"]:
                placed_from.append({"sha256": self.digests[item["feature"]], "feature": item["names"]})
            width = placed["width_m"]
            rows.append({"id": row["id"], "label": row["label"], "place_as_printed": row["place_as_printed"],
                         "time_as_printed": row["time_as_printed"], "utc": row["utc"], "locator": row["locator"],
                         "placement": row["placement"], "reference": reference, "placed_from": placed_from, "along_m": along,
                         "range_m": None if placed["range_m"] is None else [round(value, 3) for value in placed["range_m"]],
                         "outline_width_m": None if width is None else [round(value) for value in width] if isinstance(width, list) else round(width),
                         "basis": "estimate"})
            if along is not None:
                pinned.append(rows[-1])
                features.append({"type": "Feature",
                                 "properties": {"role": "estimated_anchor_position", "row": row["id"], "utc": row["utc"],
                                                "display_time": display_time(row["utc"], self.seed["display_clock"]), "along_m": along, "basis": "estimate", **own},
                                 "geometry": {"type": "Point", "coordinates": [round(value, 7) for value in
                                                                             position_at_distance(coordinates, cumulative, along)]}})
        legs = [{"from": first["id"], "to": second["id"], "basis": "interpolation", "length_m": round(second["along_m"] - first["along_m"], 3)}
                for first, second in zip(pinned, pinned[1:])]
        bundle = {
            "exhibit": {"id": EVENT, "title": self.seed["title"], "date": self.seed["date"]},
            "geometry": {"type": "FeatureCollection",
                         "source": {**geography, "bytes": len(self.kml), "placemark": self.seed["method"]["placemark"],
                                    "rings_not_drawn": {"statement": self.seed["rings_not_drawn"], "rings": self.other_rings}},
                         "features": features},
            "timeline_media": {"event": EVENT, "frames": []},
            "footage": {"event": EVENT, "sources": [], "anchors": []},
            "anchor_rows": {"event": EVENT, "rows": rows, "legs": legs},
            "clock_notes": self.notes,
        }
        if config["schema_version"] == 4:
            # The radar points stand after the pins and the member after the notes, so everything a version 3
            # package held keeps its place.
            sources, points, member = radar_track.published_of(self.folder, radar_track.frame_of(self))
            if config["radar_sources"] != sources:
                raise ValueError("The manifest and the seed of the radar track name different radar sources")
            features.extend(points)
            bundle["radar_track"] = member
        # The clock note and the history member both give the counts of injured, so one cannot change without the other.
        noted = next(note["values"] for note in self.notes["notes"] if note["id"] == "injured")
        if [(str(item["count"]), item["locator"]) for item in self.history["injured"]] != [(item["value"], item["locator"]) for item in noted]:
            raise ValueError("The history member and the clock note give different counts of injured")
        # The member stands last, so everything the package held before it keeps its place.
        bundle["history"] = self.history
        validate_replay(config, bundle)
        return bundle


def build(root):
    return Placement(root).bundle()


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Check the Bridge Creek and Moore placement, or cut its reference extract again")
    parser.add_argument("--census", type=Path, help="Directory that holds the seven Census files. Writes the extract again from them.")
    parser.add_argument("--retrieved", help="The date the Census files were fetched, as YYYY-MM-DD")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    if args.census:
        cut_extract(root, args.census, args.retrieved)
    bundle = build(root)
    print(json.dumps({"rows": [[row["id"], row["along_m"], row["range_m"], row["outline_width_m"]] for row in bundle["anchor_rows"]["rows"]]}, indent=1))


if __name__ == "__main__":
    main()
