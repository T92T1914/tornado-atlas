"""The radar part of the Bridge Creek and Moore package, compared with the kept extract.

The package carries a radar point for every placed sweep and a member
`radar_track` with one entry for every volume. Each entry is computed again
here from `exhibits/bridge-creek-moore-1999/ktlx-lowest-sweeps.json` by the
modules of the build, with the rounding of the package written out a second
time, and compared with the bundle the repository keeps. No volume is read.

A radar point is the middle of a velocity signature in one sweep of one
radar. It is not a position of the tornado, and the tests below hold the
pins, the legs, the notes and the marker to what they were before the
package carried one.
"""
import copy
import hashlib
import json
import math
import re
import unittest
from datetime import datetime, timedelta
from pathlib import Path

from atlas import radar_couplet as rc, radar_track
from atlas.bridge_creek_moore import FOLDER, Placement
from atlas.bridge_creek_moore_page import bundle_bytes
from atlas.event_package import validate_replay
from atlas import survey_anchors
from atlas.survey_anchors import RADAR_COVERAGE
from test_radar_track import kept

ROOT = Path(__file__).resolve().parents[1]
THIRD_PARTY = ROOT / "THIRD_PARTY.md"
MANIFEST = ROOT / "web" / "events" / "bridge-creek-moore-1999.json"
RADAR_ROLE = "radar_couplet_center"
PIN_ROLE = "estimated_anchor_position"
# The SHA-256 of the bundle of this event as version 3 of the manifest named it, before the package carried a radar part.
VERSION_3_BUNDLE = "ee7debd4823939baec23f5097970217957ea9628beb049f8b23ca248411ac2b1"


def millisecond(time):
    return time.strftime("%Y-%m-%dT%H:%M:%S.") + f"{time.microsecond // 1000:03d}Z"


def nearest_second(time):
    """A time to the nearest second, a half second going up, as the note prints the time of a center."""
    return (time + timedelta(milliseconds=500)).strftime("%Y-%m-%dT%H:%M:%SZ")


def gate(box, own):
    """One gate of a pair as the package gives it. The elevation is that of the radial with the azimuth and the time of the gate."""
    rows = [index for index in range(len(box.azimuths)) if (box.azimuths[index], box.times[index]) == (own.azimuth, own.time)]
    assert len(rows) == 1, rows
    return {"azimuth": own.azimuth, "elevation": box.elevations[rows[0]], "slant_range_m": own.slant_m, "time": millisecond(own.time),
            "stored_ms": round(own.stored, 2), "unfolded_ms": round(own.unfolded, 2)}


def entry(volume, judgement):
    """One sweep as the package gives it, from what the method finds in the box of the extract."""
    box, own = volume.box, judgement.placement
    made = {"volume": volume.name, "bytes": volume.size, "sha256": volume.sha256,
            "sweep": {"start": millisecond(box.start), "end": millisecond(box.end), "seam_azimuth": box.seam_azimuth,
                      "nyquist_ms": box.nyquist},
            "pair": None if own is None else {"first": gate(box, own.first), "second": gate(box, own.second),
                                             "apart_m": round(own.apart_m), "difference_ms": round(own.difference, 2)},
            "result": judgement.result}
    if judgement.variants:
        made["center"] = {"coordinates": [round(own.longitude, 5), round(own.latitude, 5)], "utc": nearest_second(own.time),
                          "height_above_antenna_m": round(own.height_m), "beam_height_m": round(own.beam_height_m),
                          "beam_width_m": round(own.beam_width_m), "range_m": round(own.range_m)}
        made["variants"] = []
        for variant in judgement.variants:
            other = variant.placement
            made["variants"].append({"name": variant.name,
                                     "coordinates": None if other is None else [round(other.longitude, 5), round(other.latitude, 5)],
                                     "away_m": None if other is None else round(variant.away_m),
                                     "difference_ms": None if other is None else round(other.difference, 2)})
    return made


def pins(config, features):
    """Seconds from the start of the clock and meters along the midline, for the features given."""
    start = datetime.fromisoformat(config["clock"]["start_utc"].replace("Z", "+00:00"))
    return [((datetime.fromisoformat(feature["properties"]["utc"].replace("Z", "+00:00")) - start).total_seconds(),
             feature["properties"]["along_m"]) for feature in features]


class RadarTrackPackageTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.placement, cls.track, cls.judged = kept()
        cls.seed = cls.track.seed
        cls.config = json.loads((ROOT / FOLDER / "replay.json").read_text(encoding="utf-8"))
        cls.manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        cls.raw = (ROOT / "web" / cls.config["bundle"]).read_bytes()
        cls.bundle = json.loads(cls.raw.decode("utf-8"))
        cls.member = cls.bundle["radar_track"]
        cls.features = cls.bundle["geometry"]["features"]
        cls.points = [feature for feature in cls.features if feature["properties"]["role"] == RADAR_ROLE]

    def without_radar(self):
        """The kept bundle with its radar points and the two later members, `radar_track` and `history`, taken out."""
        plain = {key: value for key, value in copy.deepcopy(self.bundle).items() if key not in ("radar_track", "history")}
        plain["geometry"]["features"] = [feature for feature in plain["geometry"]["features"] if feature["properties"]["role"] != RADAR_ROLE]
        return plain

    def test_the_manifest_is_version_4_and_names_the_sources_of_the_seed(self):
        self.assertEqual(self.config["schema_version"], 4)
        self.assertEqual(self.config["coverage"], RADAR_COVERAGE)
        self.assertEqual(self.config["coverage"]["positions"], "survey_time_anchors")
        sources, radar, archive = self.config["radar_sources"], self.seed["radar"], self.seed["archive"]
        self.assertEqual(sorted(sources), ["archive", "radar_position", "volumes"])
        self.assertEqual(sources["archive"], archive["source"]["url"])
        self.assertEqual(sources["archive"], "https://unidata-nexrad-level2.s3.amazonaws.com/")
        self.assertEqual(sources["volumes"], archive["volumes"])
        self.assertEqual(len(sources["volumes"]), 20)
        self.assertEqual(sources["radar_position"], {field: radar["source"][field] for field in ("key", "bytes", "sha256")})
        # The published manifest is the seed with the SHA-256 of the kept bundle.
        self.assertEqual(self.manifest, {**self.config, "bundle_sha256": hashlib.sha256(self.raw).hexdigest()})

    def test_the_kept_bundle_is_the_one_the_build_writes(self):
        built = self.placement.bundle()
        self.assertEqual(bundle_bytes(built), self.raw)
        validate_replay(self.config, built)

    def test_every_entry_is_the_sweep_the_extract_gives(self):
        entries = self.member["entries"]
        self.assertEqual(len(entries), len(self.judged))
        for (volume, judgement), kept_entry in zip(self.judged, entries):
            with self.subTest(volume=volume.name):
                self.assertEqual(kept_entry, entry(volume, judgement))
                self.assertEqual("center" in kept_entry, judgement.result != rc.NOT_PLACED)
        self.assertEqual([item["volume"] for item in entries], [volume["name"] for volume in self.config["radar_sources"]["volumes"]])

    def test_the_package_holds_20_entries_and_12_radar_points(self):
        results = [item["result"] for item in self.member["entries"]]
        self.assertEqual((len(results), results.count("placed"), results.count("in_doubt"), results.count("not_placed")), (20, 12, 5, 3))
        self.assertEqual([judgement.result for _, judgement in self.judged], results)
        self.assertEqual(len(self.points), 12)
        self.assertEqual([point["properties"]["volume"] for point in self.points],
                         [item["volume"] for item in self.member["entries"] if item["result"] == "placed"])
        # The 20 volumes all give a pair. The three sweeps that are not placed lie below the floor.
        floor = self.member["method"]["floor_ms"]
        self.assertTrue(all(item["pair"] is not None for item in self.member["entries"]))
        self.assertEqual([item["volume"] for item in self.member["entries"] if item["pair"]["difference_ms"] < floor],
                         [item["volume"] for item in self.member["entries"] if item["result"] == "not_placed"])

    def test_eleven_radar_points_lie_inside_the_clock(self):
        clock = self.config["clock"]
        stamps = [point["properties"]["utc"] for point in self.points]
        self.assertEqual(stamps, sorted(stamps))
        self.assertEqual(len(set(stamps)), 12)
        inside = [stamp for stamp in stamps if clock["start_utc"] <= stamp <= clock["end_utc"]]
        self.assertEqual(len(inside), 11)
        # The sweep of the first point ends before the first pin. The validators do not hold a radar point to the clock.
        self.assertEqual((stamps[0], clock["start_utc"]), ("1999-05-03T23:22:07Z", "1999-05-03T23:26:00Z"))
        self.assertEqual(stamps[1:], inside)

    def test_each_radar_point_is_the_center_of_its_placed_sweep_and_carries_no_text(self):
        centers = {item["volume"]: item["center"] for item in self.member["entries"] if item["result"] == "placed"}
        for point in self.points:
            properties = point["properties"]
            with self.subTest(volume=properties["volume"]):
                self.assertEqual(sorted(properties), ["basis", "beam_height_m", "beam_width_m", "height_above_antenna_m", "range_m", "role",
                                                      "utc", "volume"])
                center = centers[properties["volume"]]
                self.assertEqual(point["geometry"], {"type": "Point", "coordinates": center["coordinates"]})
                self.assertEqual({key: properties[key] for key in center if key != "coordinates"},
                                 {key: value for key, value in center.items() if key != "coordinates"})
                self.assertEqual((properties["role"], properties["basis"]), (RADAR_ROLE, "radar_signature"))
                # The four texts of a point are its role, the name of its volume, its time and its basis.
                self.assertEqual({key for key, value in properties.items() if isinstance(value, str)}, {"role", "volume", "utc", "basis"})
                self.assertRegex(properties["volume"], r"^KTLX\d{8}_\d{6}$")
        # The package holds one line, the midline, and no line with a radar role.
        self.assertEqual([feature["properties"]["role"] for feature in self.features if feature["geometry"]["type"] == "LineString"],
                         ["derived_outline_midline"])

    def test_the_pins_the_legs_and_the_notes_are_those_of_the_version_3_package(self):
        plain = self.without_radar()
        # The two counts of injured name their tabs with more words than version 3 did. With those words left out the
        # bundle has the SHA-256 it had.
        shorter = copy.deepcopy(plain)
        injured = next(note for note in shorter["clock_notes"]["notes"] if note["id"] == "injured")
        for value, tab in zip(injured["values"], ("Tornado Data tab", "Storm Data tab")):
            start, found, _ = value["locator"].partition(tab)
            self.assertEqual(found, tab)
            value["locator"] = start + tab
        self.assertEqual(hashlib.sha256(bundle_bytes(shorter)).hexdigest(), VERSION_3_BUNDLE)
        # Taken as a version 3 package, what is left validates as it did.
        older = {key: value for key, value in self.config.items() if key != "radar_sources"}
        older.update(schema_version=3, coverage={key: value for key, value in self.config["coverage"].items() if key != "radar"})
        validate_replay(older, plain)
        self.assertEqual(list(self.bundle), [*plain, "radar_track", "history"])
        self.assertEqual(self.features[:len(plain["geometry"]["features"])], plain["geometry"]["features"])
        self.assertEqual(self.features[len(plain["geometry"]["features"]):], self.points)

    def test_the_pins_a_reader_takes_by_role_are_the_13_of_the_version_3_package(self):
        # A reader of version 3 took every Point of its bundle for a pin. A reader of version 4 takes the pins by their role.
        # The browser test of this package compares the marker with and without the radar part at every second of the clock.
        plain = self.without_radar()
        before = pins(self.config, [feature for feature in plain["geometry"]["features"] if feature["geometry"]["type"] == "Point"])
        now = pins(self.config, [feature for feature in self.features if feature["properties"]["role"] == PIN_ROLE])
        self.assertEqual(now, before)
        self.assertEqual((len(now), now[0][0], now[-1][0]), (13, 0, 4920))
        # The bundle holds 25 Points, 13 pins and 12 radar points, and a radar point has no distance along the midline.
        self.assertEqual(len([feature for feature in self.features if feature["geometry"]["type"] == "Point"]), 25)
        self.assertTrue(all("along_m" not in point["properties"] for point in self.points))

    def test_a_distance_that_rounds_onto_a_limit_stops_the_build(self):
        # The method compares a distance with its limit before rounding, and the checks of a package compare it after.
        method = self.seed["method"]
        volume, judgement = next(item for item in self.judged if item[1].result == rc.PLACED)
        self.assertEqual(radar_track.entry_of(volume, judgement, method), entry(volume, judgement))
        own, limit, doubt = judgement.placement, method["pair_limit_m"], method["doubt_m"]
        self.assertEqual((limit, doubt), (1850.0, 1000.0))

        def apart(distance):
            return radar_track.entry_of(volume, judgement._replace(placement=own._replace(apart_m=distance)), method)["pair"]["apart_m"]

        def away(distance):
            first = judgement.variants[0]._replace(away_m=distance)
            return radar_track.entry_of(volume, judgement._replace(variants=(first, *judgement.variants[1:])), method)["variants"][0]["away_m"]

        # A pair 1,849.6 m apart is a pair of the method. Given as 1,850 m it would be none for the checks.
        with self.assertRaisesRegex(ValueError, "The distance between the two gates of a pair rounds onto a limit of the method"):
            apart(limit - 0.4)
        self.assertEqual(apart(limit - 0.6), 1849)
        # A variant 1,000.4 m away puts its sweep in doubt. Given as 1,000 m it would put nothing in doubt.
        with self.assertRaisesRegex(ValueError, "The distance of a variant rounds onto a limit of the method"):
            away(doubt + 0.4)
        self.assertEqual((away(doubt - 0.4), away(doubt), away(doubt + 0.6)), (1000, 1000, 1001))
        # No distance of the kept package lies closer than 4 m to its limit.
        entries = self.member["entries"]
        self.assertEqual(max(item["pair"]["apart_m"] for item in entries), 1846)
        distances = [variant["away_m"] for item in entries for variant in item.get("variants", []) if variant["away_m"] is not None]
        self.assertEqual(min(abs(distance - doubt) for distance in distances), 70)

    def test_the_kept_package_lies_inside_the_tolerances_by_the_margins_the_guide_states(self):
        # The checks place a gate on a sphere and the build places it on the ellipsoid. On the ellipsoid of WGS 84 a degree of
        # latitude is shortest at the equator, where the sphere of the method is 0.56 percent too large.
        major, flattening = 6378137.0, 1 / 298.257223563
        meridian_at_equator = major * (1 - flattening) ** 2
        self.assertEqual(round(100 * (self.member["method"]["earth_radius_m"] / meridian_at_equator - 1), 2), 0.56)
        radar, radius = self.member["radar"], self.member["method"]["earth_radius_m"]
        station, off, shares, sizes = [radar["longitude"], radar["latitude"]], [], [], []
        for item in self.member["entries"]:
            if "center" not in item:
                continue
            center, (first, second) = item["center"], (item["pair"]["first"], item["pair"]["second"])
            reached = [survey_anchors._reached(station, gate["azimuth"], gate["slant_range_m"], radius) for gate in (first, second)]
            halfway = [(reached[0][0] + reached[1][0]) / 2, (reached[0][1] + reached[1][1]) / 2]
            off.append(survey_anchors._great_circle_m(center["coordinates"], halfway, radius))
            shares.append(off[-1] / center["range_m"])
            slant = (first["slant_range_m"] + second["slant_range_m"]) / 2
            sizes += [abs(center["beam_height_m"] - slant * math.radians(self.member["method"]["beam_degrees"])),
                      abs(center["beam_width_m"] - slant * math.radians(self.member["method"]["effective_beam_degrees"]))]
        self.assertEqual(len(off), 17)
        # The largest distance of a center from the place halfway between its gates is 139 m, 0.23 percent of its range.
        self.assertEqual((round(max(off)), round(100 * max(shares), 2)), (139, 0.23))
        self.assertLess(max(sizes), 0.5)
        # At the range of the first radar point the check allows about 600 m.
        first_point = self.points[0]["properties"]
        self.assertEqual(first_point["range_m"], 60242)
        self.assertEqual(round(survey_anchors.DISTANCE_SHARE * first_point["range_m"] + survey_anchors.DISTANCE_SLACK_M), 605)

    def test_the_member_gives_the_method_the_radar_and_the_gaps_of_the_seed(self):
        radar, archive = self.seed["radar"], self.seed["archive"]
        self.assertEqual(sorted(self.member), ["archive", "entries", "event", "method", "radar"])
        self.assertEqual(self.member["event"], self.config["event_id"])
        self.assertEqual(self.member["method"], self.seed["method"])
        self.assertEqual(self.member["radar"], {key: value for key, value in radar.items() if key != "precision"})
        self.assertEqual((self.member["radar"]["latitude"], self.member["radar"]["longitude"]), (35.33336, -97.27776))
        self.assertEqual(self.member["archive"]["gaps"], archive["gaps"])
        self.assertEqual(self.member["archive"]["short_files"], archive["short_files"])
        self.assertEqual(len(archive["gaps"]), 2)
        self.assertEqual([item["name"] for item in archive["short_files"]], ["KTLX19990503_224404", "KTLX19990503_230052"])

    def test_the_member_carries_the_statement_the_terms_of_the_archive_ask_for(self):
        statement = self.member["archive"]["statement"]
        self.assertEqual(statement, self.seed["archive"]["package_statement"])
        self.assertIn("from the NOAA NEXRAD Level II archive", statement)
        self.assertIn("NEXRAD on AWS was accessed on December 26, 2026 from https://registry.opendata.aws/noaa-nexrad.", statement)
        self.assertIn("The track is not the original, unaltered NOAA data.", statement)
        self.assertIn("No endorsement by NOAA or affiliation with NOAA is stated or implied.", statement)
        self.assertNotIn('"', statement)
        third = re.sub(r"\s+", " ", THIRD_PARTY.read_text(encoding="utf-8"))
        self.assertIn(f'carries this statement in its member `radar_track`, word for word. "{statement}"', third)

    def test_no_text_of_the_member_calls_anything_a_finding_or_a_tornado_position(self):
        def texts(value):
            if isinstance(value, str):
                yield value
            elif isinstance(value, dict):
                for item in value.values():
                    yield from texts(item)
            elif isinstance(value, list):
                for item in value:
                    yield from texts(item)

        found = list(texts(self.member))
        self.assertGreater(len(found), 100)
        for text in found:
            self.assertNotRegex(text, r"(?i)\b(observed|surveyed|measured|tornado)\b")

    def test_a_manifest_that_names_other_sources_than_the_seed_is_refused(self):
        for label, change in (("a digest", lambda sources: sources["volumes"][3].update(sha256="0" * 64)),
                              ("a volume", lambda sources: sources["volumes"].pop()),
                              ("the archive", lambda sources: sources.update(archive="https://example.org/")),
                              ("the position file", lambda sources: sources["radar_position"].update(bytes=1))):
            with self.subTest(label):
                placement = Placement(ROOT)
                change(placement.config["radar_sources"])
                with self.assertRaisesRegex(ValueError, "The manifest and the seed of the radar track name different radar sources"):
                    placement.bundle()

    def test_the_radar_part_is_computed_once_and_handed_out_as_copies(self):
        frame = radar_track.frame_of(self.placement)
        first, second = radar_track.published_of(ROOT / FOLDER, frame), radar_track.published_of(ROOT / FOLDER, frame)
        self.assertEqual(first, second)
        first[2]["entries"][0]["result"] = "changed"
        first[1].clear()
        self.assertEqual(radar_track.published_of(ROOT / FOLDER, frame), second)
        sources, points, member = second
        self.assertEqual((sources, points, member), (self.config["radar_sources"], self.points, self.member))
        # What `published` gives for the track and its results is what the kept copy holds.
        self.assertEqual(json.loads(json.dumps(radar_track.published(self.track, self.judged))), second)


if __name__ == "__main__":
    unittest.main()
