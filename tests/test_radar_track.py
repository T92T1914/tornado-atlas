"""The kept extract of the KTLX volumes and the radar couplets placed from it.

The first tests cut an extract from a volume written here, byte by byte, in
which nothing is a radar observation. They show that a box read back from an
extract is the box the volume gives, and what the cutter and the reader
refuse. The tests after them read the extract the repository keeps and
compute the first table of the design note from it, with no volume present.
Three more tests run where a directory holds the 20 volumes.
"""
import copy
import datetime
import functools
import gzip
import hashlib
import json
import os
import re
import bz2
import shutil
import struct
import tempfile
import types
import unittest
from pathlib import Path

from atlas import level2, radar_couplet as rc, radar_track
from atlas.bridge_creek_moore import FOLDER, Placement
from atlas.outline_midline import Plane
from test_level2 import radial, record, volume

ROOT = Path(__file__).resolve().parents[1]
NOTE = ROOT / "docs" / "bridge-creek-moore-radar-track.md"
THIRD_PARTY = ROOT / "THIRD_PARTY.md"
VOLUME_ROW = re.compile(
    r"^\| `(KTLX\d{8}_\d{6})` \| ([\d,]+) \| `([0-9a-f]{64})` \| [\d,]+ \| (\d\d:\d\d:\d\d) to (\d\d:\d\d:\d\d) \|$", re.MULTILINE)
PAIR_ROW = re.compile(
    r"^\| `(\d{8}_\d{6})` \| (\d\d:\d\d:\d\d) \| ([\d.]+) \| ([\d.]+) \| ([\d,]+) \| ([\d,]+) \| ([\d,]+) \| ([\d,]+) \| ([\d.]+) \| "
    r"([^|]*) \| (placed|in doubt|not placed) \|$", re.MULTILINE)
UTC = datetime.timezone.utc
STEP = 180.0 / 4096.0
# A frame written for the tests: a rectangle about 25 to 35 km west of the radar of the seed.
WEST = [[-97.665, 35.300], [-97.555, 35.300], [-97.555, 35.330], [-97.665, 35.330], [-97.665, 35.300]]
WRITTEN_FRAME = radar_track.Frame(Plane(-97.61, 35.315), WEST, "0" * 64)
WRITTEN_NAME = "KTLX20000101_120000"
WRITTEN_KEY = f"2000/01/01/KTLX/{WRITTEN_NAME}.gz"
GATES = 200
CUT_ONCE = {}


@functools.lru_cache(maxsize=None)
def kept():
    """The placement of the package, the track of the kept extract and the result of every sweep, computed once for all tests."""
    placement = Placement(ROOT)
    track = radar_track.read(ROOT / FOLDER, radar_track.frame_of(placement))
    return placement, track, radar_track.judged(track)


def half_second(time):
    """A time rounded to the nearest second, as the note prints the times of a sweep."""
    return (time + datetime.timedelta(milliseconds=500)).strftime("%H:%M:%S")


def written_volume(*, without=(), radials=375, start=2048, step=22):
    """A volume with one Doppler sweep of a little more than one turn. Every stored byte follows from its radial and gate.

    The radials are 22 coded steps apart, a little under one degree, and the
    sweep starts at 90 degrees. Their elevations take the two values the
    archived sweeps record. `without` names radials to leave out, counted in
    the order recorded. `start` and `step` give another first azimuth and
    another step, in coded steps.
    """
    records = []
    for number in range(radials):
        if number in without:
            continue
        stored = bytes((number * 7 + gate * 3) % 254 + 2 for gate in range(GATES))
        records.append(record(1, radial(milliseconds=43_200_000 + 51 * number, azimuth=(start + step * number) % 8192 * STEP,
                                        azimuth_number=number + 1, elevation=(10 + number % 2) * STEP, velocity=stored),
                              milliseconds=43_200_000 + 51 * number))
    return gzip.compress(volume(records), mtime=0)


def declared(raw, name=WRITTEN_NAME, key=WRITTEN_KEY):
    return {"name": name, "key": key, "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


class WrittenFolder:
    """An exhibit folder and a directory of volumes in a temporary place, with the seed of the repository.

    The seed lists the one volume written here in place of the 20 archived ones.
    """

    def __init__(self, test, raw=None, seed=None):
        base = Path(tempfile.mkdtemp())
        test.addCleanup(shutil.rmtree, base, True)
        self.folder, self.directory = base / "exhibit", base / "volumes"
        self.folder.mkdir()
        self.directory.mkdir()
        self.seed = copy.deepcopy(seed or radar_track.read_json(ROOT / FOLDER / radar_track.SEED_NAME))
        self.path = self.folder / self.seed["extract"]["file"]
        self.raw = written_volume() if raw is None else raw
        (self.directory / f"{WRITTEN_NAME}.gz").write_bytes(self.raw)
        self.list([declared(self.raw)])

    def list(self, volumes):
        """Write the seed with another list of volumes."""
        self.seed["archive"]["volumes"] = volumes
        (self.folder / radar_track.SEED_NAME).write_text(json.dumps(self.seed), encoding="utf-8")

    def cut(self):
        return radar_track.cut_extract(self.folder, WRITTEN_FRAME, self.directory)

    def with_cut(self):
        """The folder with the extract of its volume in place. The volume written by default is cut once for all tests."""
        assert self.raw == CUT_ONCE.setdefault("raw", self.raw), "Only the volume written by default is cut once"
        if "extract" not in CUT_ONCE:
            CUT_ONCE["extract"] = radar_track.dump_extract(self.cut()).encode("utf-8")
        self.path.write_bytes(CUT_ONCE["extract"])
        return self

    def read(self, frame=WRITTEN_FRAME):
        return radar_track.read(self.folder, frame)

    def rewrite(self, change):
        document = radar_track.read_json(self.path)
        change(document)
        self.path.write_bytes(radar_track.dump_extract(document).encode("utf-8"))


class WrittenVolumeTest(unittest.TestCase):
    def test_a_box_read_from_the_extract_is_the_box_the_volume_gives(self):
        written = WrittenFolder(self)
        document = written.cut()
        track = written.read()
        sweep = rc.order(rc.lowest_doppler_sweep(level2.read_volume(written.raw)), track.corridor.pivot)
        box = track.corridor.box(sweep)
        (kept,) = track.volumes
        self.assertEqual(kept.box, box)
        self.assertEqual((kept.name, kept.key, kept.size, kept.sha256),
                         (WRITTEN_NAME, WRITTEN_KEY, len(written.raw), hashlib.sha256(written.raw).hexdigest()))
        # Radials 372 to 374 are recorded after the antenna is back within half a degree of 90 degrees.
        self.assertEqual((kept.radials_kept, kept.radials_left_out, sweep.left_out, box.seam_azimuth), (372, 3, 3, 90.0))
        self.assertEqual((box.resolution, box.nyquist, box.first_gate_m, box.gate_m), (2, 26.1, -375, 250))
        self.assertEqual(sorted(set(box.elevations)), [10 * STEP, 11 * STEP])
        # The box holds the bytes of its own radials and gates and no others.
        first = box.azimuths[0]
        number = round(((first - 90.0) % 360.0) / (22 * STEP))
        self.assertEqual(box.stored[0], bytes((number * 7 + gate * 3) % 254 + 2 for gate in range(box.first_gate, box.first_gate + len(box.stored[0]))))
        self.assertEqual(box.times[0], datetime.datetime(1999, 5, 3, 12, 0, 0, tzinfo=UTC) + datetime.timedelta(milliseconds=51 * number))
        self.assertEqual(document, radar_track.read_json(written.path))
        self.assertEqual(radar_track.dump_extract(document).encode("utf-8"), written.path.read_bytes())
        self.assertNotIn(b"\r", written.path.read_bytes())
        # One line for each radial with no space in it, and a line break at the end of the file.
        lines, rows = written.path.read_text(encoding="utf-8").split("\n"), document["volumes"][0]["radials"]
        self.assertEqual(len(lines), len(rows) + 12)
        self.assertEqual(lines[8], "   " + json.dumps(rows[0], separators=(",", ":")) + ",")
        self.assertEqual(lines[7 + len(rows)], "   " + json.dumps(rows[-1], separators=(",", ":")))
        self.assertNotIn(" ", lines[8].strip())
        self.assertEqual(lines[-4:], ["  ]}", " ]", "}", ""])

    def test_a_frame_takes_the_plane_the_ring_and_the_digest_of_a_placement(self):
        placement = types.SimpleNamespace(plane=WRITTEN_FRAME.plane, ring=WEST, config={"geography_source": {"sha256": "ab" * 32}})
        self.assertEqual(radar_track.frame_of(placement), (WRITTEN_FRAME.plane, WEST, "ab" * 32))

    def test_the_extract_names_what_it_was_cut_with(self):
        written = WrittenFolder(self).with_cut()
        document = radar_track.read_json(written.path)
        # The ring is named by the digest of its coordinates in this form.
        ring = b"[[-97.665,35.3],[-97.555,35.3],[-97.555,35.33],[-97.665,35.33],[-97.665,35.3]]"
        self.assertEqual(document["cut_with"], {
            "outline_sha256": "0" * 64, "ring_sha256": hashlib.sha256(ring).hexdigest(),
            "plane_origin": {"longitude": -97.61, "latitude": 35.315}, "radar": {"latitude": 35.33336, "longitude": -97.27776},
            "earth_radius_m": 6371000.0, "earth_factor": 4.0 / 3.0, "turn_left_out_degrees": 0.5, "margin_m": 3000.0, "box_radials": 3,
            "box_gates": 12, "refused_step_degrees": 1.6})
        self.assertEqual(document["archive"], written.seed["archive"]["source"])
        self.assertEqual(document["statement"], written.seed["archive"]["statement"])
        self.assertEqual(document["radial_fields"], ["azimuth", "elevation", "time", "velocity"])
        self.assertEqual(list(document), ["event", "statement", "archive", "cut_with", "radial_fields", "volumes"])

    def test_an_extract_cut_with_anything_else_is_not_read(self):
        written = WrittenFolder(self).with_cut()
        moved = [WEST[0], [-97.556, 35.300], *WEST[2:]]
        for other in (radar_track.Frame(WRITTEN_FRAME.plane, WEST, "1" * 64), radar_track.Frame(WRITTEN_FRAME.plane, moved, "0" * 64),
                      radar_track.Frame(Plane(-97.60, 35.315), WEST, "0" * 64), radar_track.Frame(Plane(-97.61, 35.31), WEST, "0" * 64)):
            with self.subTest(other=other), self.assertRaisesRegex(ValueError, "cut with another outline, another plane"):
                written.read(other)
        for change in ({"margin_m": 2000.0}, {"box_radials": 4}, {"box_gates": 11}, {"turn_left_out_degrees": 1.0},
                       {"earth_factor": 1.0}, {"earth_radius_m": 6_378_137.0}):
            seed = copy.deepcopy(written.seed)
            seed["method"].update(change)
            (written.folder / radar_track.SEED_NAME).write_text(json.dumps(seed), encoding="utf-8")
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, "cut with another outline"):
                written.read()
        for field, value in (("latitude", 35.3), ("longitude", -97.3)):
            seed = copy.deepcopy(written.seed)
            seed["radar"][field] = value
            (written.folder / radar_track.SEED_NAME).write_text(json.dumps(seed), encoding="utf-8")
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "cut with another outline"):
                written.read()
        # The step of refusal is part of the cut, because the reader cannot repeat the refusal over the whole sweep.
        seed = copy.deepcopy(written.seed)
        seed["extract"]["refused_step_degrees"] = 2.0
        (written.folder / radar_track.SEED_NAME).write_text(json.dumps(seed), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "or another step of refusal"):
            written.read()
        # A number of the method that decides no box may change without a new cut.
        seed = copy.deepcopy(written.seed)
        seed["method"]["floor_ms"] = 45.0
        (written.folder / radar_track.SEED_NAME).write_text(json.dumps(seed), encoding="utf-8")
        self.assertEqual(written.read().corridor.method.floor_ms, 45.0)

    def test_the_cutter_takes_each_number_from_the_seed(self):
        usual = radar_track.read_json(WrittenFolder(self).with_cut().path)["volumes"][0]

        def cut_with(**numbers):
            seed = copy.deepcopy(radar_track.read_json(ROOT / FOLDER / radar_track.SEED_NAME))
            seed["method"].update(numbers)
            return WrittenFolder(self, seed=seed).cut()["volumes"][0]

        # Radial k has turned k steps of 22 coded units. It is kept while that is less than a turn less the angle left out.
        turned = cut_with(turn_left_out_degrees=2.0)["sweep"]
        kept = sum(1 for number in range(375) if number * 22 * STEP < 358.0)
        self.assertEqual((turned["radials_kept"], turned["radials_left_out"]), (kept, 375 - kept))
        self.assertNotEqual(kept, usual["sweep"]["radials_kept"])
        wider = cut_with(box_radials=5)["box"]
        self.assertEqual((wider["radials"], wider["first_radial"]), (usual["box"]["radials"] + 4, usual["box"]["first_radial"] - 2))
        longer = cut_with(box_gates=10)["box"]
        self.assertEqual((longer["gates"], longer["first_gate"]), (usual["box"]["gates"] - 4, usual["box"]["first_gate"] + 2))
        narrow = cut_with(margin_m=1000.0)["box"]
        self.assertLess(narrow["radials"], usual["box"]["radials"])
        self.assertLess(narrow["gates"], usual["box"]["gates"])
        # A limit below the step of the written sweep refuses every box of it.
        seed = copy.deepcopy(radar_track.read_json(ROOT / FOLDER / radar_track.SEED_NAME))
        seed["extract"]["refused_step_degrees"] = 0.9
        with self.assertRaisesRegex(ValueError, r"0\.97 degrees apart"):
            WrittenFolder(self, seed=seed).cut()

    def test_a_volume_that_differs_from_the_one_listed_is_refused_before_anything_is_written(self):
        written = WrittenFolder(self).with_cut()
        before = written.path.read_bytes()
        (written.directory / f"{WRITTEN_NAME}.gz").write_bytes(written_volume(radials=374))
        with self.assertRaisesRegex(ValueError, f"{WRITTEN_NAME}.gz differs from the volume the seed lists. Nothing was written."):
            written.cut()
        self.assertEqual(written.path.read_bytes(), before)
        # One byte more is another size, and one byte changed is another file of the same size.
        for other in (written.raw + b"\x00", written.raw[:-1] + bytes([written.raw[-1] ^ 1])):
            (written.directory / f"{WRITTEN_NAME}.gz").write_bytes(other)
            with self.subTest(size=len(other)), self.assertRaisesRegex(ValueError, "differs from the volume the seed lists"):
                written.cut()
        (written.directory / f"{WRITTEN_NAME}.gz").unlink()
        with self.assertRaisesRegex(ValueError, f"{WRITTEN_NAME}.gz could not be read. Nothing was written."):
            written.cut()
        self.assertEqual(written.path.read_bytes(), before)

    def test_every_volume_is_compared_before_any_of_them_is_read(self):
        """The second volume differs. The first would stop the cut as a volume, and the cut never comes to read it."""
        written = WrittenFolder(self)
        other = "KTLX20000101_120500"
        not_a_volume = b"not a volume"
        (written.directory / f"{WRITTEN_NAME}.gz").write_bytes(not_a_volume)
        (written.directory / f"{other}.gz").write_bytes(b"another file")
        written.list([declared(not_a_volume), declared(b"the listed file", other, f"2000/01/01/KTLX/{other}.gz")])
        with self.assertRaisesRegex(ValueError, f"{other}.gz differs from the volume the seed lists"):
            written.cut()
        self.assertFalse(written.path.exists())
        # With the second file as listed, the cut comes to read the first and stops there.
        written.list([declared(not_a_volume), declared(b"another file", other, f"2000/01/01/KTLX/{other}.gz")])
        with self.assertRaises(ValueError) as stopped:
            written.cut()
        self.assertNotIn("the seed lists", str(stopped.exception))
        self.assertFalse(written.path.exists())

    def test_the_cutter_reads_the_volumes_the_seed_lists_and_not_those_of_a_kept_extract(self):
        written = WrittenFolder(self).with_cut()
        whole = written.path.read_bytes()
        # An extract with no volume in it is written again whole.
        written.rewrite(lambda d: d["volumes"].clear())
        written.cut()
        self.assertEqual(written.path.read_bytes(), whole)
        other = declared(written.raw, "KTLX20000101_120500", "2000/01/01/KTLX/KTLX20000101_120500.gz")
        for words, volumes in (("each volume once, in order of time", []),
                               ("each volume once, in order of time", [other, declared(written.raw)]),
                               ("each volume once, in order of time", [declared(written.raw)] * 2),
                               ("by its name, its key, its size and its SHA-256", [{**declared(written.raw), "records": 1}]),
                               ("by its name, its key, its size and its SHA-256", [{"name": WRITTEN_NAME, "key": WRITTEN_KEY}]),
                               ("named for its radar", [declared(written.raw, "KOUN20000101_120000", "2000/01/01/KOUN/KOUN20000101_120000.gz")]),
                               ("named for its radar", [declared(written.raw, key="2000/01/01/KTLX/KTLX20000101_120500.gz")]),
                               ("named for its radar", [declared(written.raw, "KTLX-20000101", "2000/01/01/KTLX/KTLX-20000101.gz")]),
                               ("named for its radar", [declared(written.raw, key=7)]),
                               ("named for its radar", [declared(written.raw, name=None)]),
                               ("needs a size and a SHA-256", [{**declared(written.raw), "sha256": "0" * 63}]),
                               ("needs a size and a SHA-256", [{**declared(written.raw), "sha256": None}]),
                               ("needs a size and a SHA-256", [{**declared(written.raw), "bytes": 0}]),
                               ("needs a size and a SHA-256", [{**declared(written.raw), "bytes": float(len(written.raw))}])):
            written.list(volumes)
            with self.subTest(words=words, cut=True), self.assertRaisesRegex(ValueError, words):
                written.cut()
            with self.subTest(words=words, cut=False), self.assertRaisesRegex(ValueError, words):
                written.read()
        self.assertEqual(written.path.read_bytes(), whole)

    def test_a_box_with_a_radial_missing_is_not_cut(self):
        whole = radar_track.read_json(WrittenFolder(self).with_cut().path)["volumes"][0]
        # The radial in the middle of the box, by the number it was recorded with.
        middle = whole["radials"][whole["box"]["radials"] // 2][0]
        number = round(((middle - 90.0) % 360.0) / (22 * STEP))
        written = WrittenFolder(self, raw=written_volume(without=(number,)))
        with self.assertRaisesRegex(ValueError, r"1\.93 degrees apart, and a step of 1\.6 degrees or more is read as a missing radial"):
            written.cut()
        self.assertFalse(written.path.exists())
        # The cutter reads the whole sweep in the order recorded, so a radial missing far from the box stops the cut too.
        far = (number + 180) % 372
        elsewhere = WrittenFolder(self, raw=written_volume(without=(far,)))
        with self.assertRaisesRegex(ValueError, r"1\.93 degrees apart"):
            elsewhere.cut()
        self.assertFalse(elsewhere.path.exists())
        # The radials left out at the end of the turn are read as well. Radial 373 is the last but one recorded.
        late = WrittenFolder(self, raw=written_volume(without=(373,)))
        with self.assertRaisesRegex(ValueError, r"1\.93 degrees apart"):
            late.cut()
        self.assertFalse(late.path.exists())

    def test_a_radial_missing_beside_a_seam_is_refused_though_the_seam_stays_below_the_limit(self):
        """A sweep that starts at 270 degrees with radials 20 coded steps apart, so its seam lies in the box and is 12 steps wide."""
        def seam_of(rows):
            return next(place for place, (before, after) in enumerate(zip(rows, rows[1:])) if after[2] < before[2])

        written = WrittenFolder(self, raw=written_volume(start=6144, step=20, radials=413))
        entry = written.cut()["volumes"][0]
        rows = entry["radials"]
        place = seam_of(rows)
        # Radials 0 to 409 are kept. The seam lies between radial 409 and radial 0.
        self.assertEqual((entry["sweep"]["radials_kept"], entry["sweep"]["radials_left_out"], entry["sweep"]["seam_azimuth"]), (410, 3, 270.0))
        self.assertEqual((rows[place][0], rows[place + 1][0]), (270.0 - 12 * STEP, 270.0))
        self.assertEqual((rows[place][2], rows[place + 1][2]), (entry["sweep"]["end"], entry["sweep"]["start"]))
        (kept,) = written.read().volumes
        self.assertEqual(kept.box, written.read().corridor.box(rc.order(rc.lowest_doppler_sweep(level2.read_volume(written.raw)),
                                                                        written.read().corridor.pivot)))
        limit = written.seed["extract"]["refused_step_degrees"]
        self.assertLess(32 * STEP, limit)
        # Without radial 409 the seam is 32 steps wide, below the limit. The order recorded shows a step of 40.
        short = WrittenFolder(self, raw=written_volume(start=6144, step=20, radials=413, without=(409,)))
        with self.assertRaisesRegex(ValueError, r"1\.76 degrees apart"):
            short.cut()
        self.assertFalse(short.path.exists())
        # A sweep that stops two radials short of the turn is recorded in even steps. Its seam of 52 steps stops the cut.
        stopped = WrittenFolder(self, raw=written_volume(start=6144, step=20, radials=408))
        with self.assertRaisesRegex(ValueError, r"2\.29 degrees apart"):
            stopped.cut()
        self.assertFalse(stopped.path.exists())
        # A sweep that stops on its last radial kept, or one short of it, leaves no radial out. Its seam of 12 or 32 steps is
        # below the limit, and its box is refused.
        for raw in (written_volume(start=6144, step=20, radials=409), written_volume(start=6144, step=20, radials=410)):
            ended = WrittenFolder(self, raw=raw)
            with self.assertRaisesRegex(ValueError, "holds the seam of a sweep that left no radial out"):
                ended.cut()
            self.assertFalse(ended.path.exists())
        # With one radial left out the sweep is read, and a sweep that left none out is read when its seam lies outside the box.
        self.assertEqual(WrittenFolder(self, raw=written_volume(start=6144, step=20, radials=411)).cut()["volumes"][0]["sweep"]["radials_left_out"], 1)
        self.assertEqual(WrittenFolder(self, raw=written_volume(radials=372)).cut()["volumes"][0]["sweep"]["radials_left_out"], 0)
        # A sweep that turns toward lesser azimuth is refused as that and not as a sweep with a radial missing.
        with self.assertRaisesRegex(ValueError, "does not turn toward greater azimuth"):
            WrittenFolder(self, raw=written_volume(step=-22)).cut()
        # The reader holds no radial outside the box. It refuses the same seam by the times of its two radials.
        for name, gone in (("the last radial of the sweep", place), ("the first radial of the sweep", place + 1)):
            def without(document, gone=gone):
                document["volumes"][0]["radials"].pop(gone)
                document["volumes"][0]["box"]["radials"] -= 1

            written.cut()
            written.rewrite(without)
            left = radar_track.read_json(written.path)["volumes"][0]["radials"]
            self.assertEqual((left[seam_of(left) + 1][0] - left[seam_of(left)][0]) % 360.0, 32 * STEP)
            with self.subTest(gone=name), self.assertRaisesRegex(ValueError, "does not lie between the last and the first radial of its sweep"):
                written.read()
        # The reader refuses the seam of a sweep whose entry counts no radial left out.
        written.cut()
        written.rewrite(lambda document: document["volumes"][0]["sweep"].update(radials_left_out=0))
        with self.assertRaisesRegex(ValueError, "holds the seam of a sweep that left no radial out"):
            written.read()
        # A box in which the times fall twice has no single seam.
        def swapped(document):
            rows = document["volumes"][0]["radials"]
            rows[2][2], rows[3][2] = rows[3][2], rows[2][2]

        written.cut()
        written.rewrite(swapped)
        with self.assertRaisesRegex(ValueError, "does not lie between the last and the first radial of its sweep"):
            written.read()

    def test_two_neighbors_at_the_limit_or_farther_apart_are_refused(self):
        limit = radar_track.read_json(ROOT / FOLDER / radar_track.SEED_NAME)["extract"]["refused_step_degrees"]
        self.assertEqual(limit, 1.6)
        # 36 coded steps are the widest two neighbors can be apart below the limit of the seed.
        self.assertLess(36 * STEP, limit)
        self.assertGreater(37 * STEP, limit)
        radar_track.neighbors((10.0, 10.0 + 36 * STEP, 10.0 + 72 * STEP), limit)
        radar_track.neighbors((360.0 - 18 * STEP, 18 * STEP), limit)
        for azimuths in ((10.0, 11.0, 11.0 + 37 * STEP), (360.0 - STEP, 36 * STEP), (10.0, 9.5)):
            with self.subTest(azimuths=azimuths), self.assertRaisesRegex(ValueError, "is read as a missing radial"):
                radar_track.neighbors(azimuths, limit)
        # A step of the limit itself is refused.
        radar_track.neighbors((10.0, 11.25), 1.5)
        with self.assertRaisesRegex(ValueError, r"1\.50 degrees apart, and a step of 1\.5 degrees or more is read as a missing radial"):
            radar_track.neighbors((10.0, 11.5), 1.5)

    def test_an_extract_that_cannot_be_read_is_refused(self):
        def first(document):
            return document["volumes"][0]

        def later(entry):
            other = copy.deepcopy(entry)
            other.update(name="KTLX20000101_120500", key="2000/01/01/KTLX/KTLX20000101_120500.gz")
            return other

        cases = (
            ("does not hold the radials it declares", lambda d: first(d)["radials"].pop()),
            ("is read as a missing radial", lambda d: first(d)["radials"].pop(3) and first(d)["box"].update(radials=first(d)["box"]["radials"] - 1)),
            ("does not hold the gates its box declares", lambda d: first(d)["radials"][2].__setitem__(3, first(d)["radials"][2][3][2:])),
            ("velocity bytes that cannot be read", lambda d: first(d)["radials"][2].__setitem__(3, "zz" * first(d)["box"]["gates"])),
            ("velocity bytes that cannot be read", lambda d: first(d)["radials"][2].__setitem__(3, None)),
            ("something other than the four fields", lambda d: first(d)["radials"][2].append(0)),
            ("is not in degrees from 0 to 360", lambda d: first(d)["radials"][2].__setitem__(0, 360.0)),
            ("is not in degrees from 0 to 360", lambda d: first(d)["radials"][2].__setitem__(1, -0.5)),
            ("is not in degrees from 0 to 360", lambda d: first(d)["radials"][2].__setitem__(1, "0.4")),
            ("has the form 1999-05-03T23:16:53.123Z", lambda d: first(d)["radials"][2].__setitem__(2, "1999-05-03 12:00:00")),
            ("lies outside the time of its sweep", lambda d: first(d)["radials"][2].__setitem__(2, "1999-05-03T12:01:00.000Z")),
            ("lies outside the time of its sweep", lambda d: first(d)["radials"][2].__setitem__(2, "1999-05-03T11:59:59.999Z")),
            ("is placed by whole counts", lambda d: first(d)["box"].update(first_gate=-1)),
            ("is placed by whole counts", lambda d: first(d)["box"].update(first_radial=1.0)),
            ("is placed by whole counts", lambda d: first(d)["box"].update(first_gate=1_000_000)),
            ("is placed by whole counts", lambda d: first(d)["box"].update(first_gate=10 ** 400)),
            ("does not hold the radials it declares", lambda d: first(d)["box"].update(first_radial=372)),
            ("is described by numbers", lambda d: first(d)["sweep"].update(radials_kept=372.0)),
            ("is described by numbers", lambda d: first(d)["sweep"].update(radials_left_out=-1)),
            ("is described by numbers", lambda d: first(d)["sweep"].update(radials_left_out=1_000_000)),
            ("is described by numbers", lambda d: first(d)["sweep"].update(radials_kept=10 ** 400)),
            ("is described by numbers", lambda d: first(d)["sweep"].update(radials_kept=-1)),
            ("is described by numbers", lambda d: first(d)["sweep"].update(mean_elevation="0.46")),
            ("is described by numbers", lambda d: first(d)["sweep"].update(nyquist_ms=None)),
            ("is described by numbers", lambda d: first(d)["sweep"].update(gate_m=[250])),
            ("is described by numbers", lambda d: first(d)["sweep"].update(first_gate_m="-375")),
            ("is described by numbers", lambda d: first(d)["sweep"].update(seam_azimuth=None)),
            ("is described by numbers", lambda d: first(d)["sweep"].update(velocity_resolution="2")),
            ("is described by numbers", lambda d: first(d)["sweep"].update(mean_elevation=float("nan"))),
            ("is described by numbers", lambda d: first(d)["sweep"].update(nyquist_ms=float("inf"))),
            ("is described by numbers", lambda d: first(d)["sweep"].update(nyquist_ms=float("-inf"))),
            ("is described by numbers", lambda d: first(d)["sweep"].update(gate_m=10 ** 400)),
            ("is described by numbers", lambda d: first(d)["sweep"].update(gate_m=1_000_000)),
            ("is described by numbers", lambda d: first(d)["sweep"].update(first_gate_m=-1_000_000)),
            ("needs a Nyquist velocity and a gate length above zero", lambda d: first(d)["sweep"].update(nyquist_ms=0)),
            ("needs a Nyquist velocity and a gate length above zero", lambda d: first(d)["sweep"].update(nyquist_ms=-26.1)),
            ("needs a Nyquist velocity and a gate length above zero", lambda d: first(d)["sweep"].update(gate_m=0)),
            ("needs a Nyquist velocity and a gate length above zero", lambda d: first(d)["sweep"].update(gate_m=-250)),
            ("a known code for the step of its velocities", lambda d: first(d)["sweep"].update(velocity_resolution=3)),
            ("are in degrees from 0 to 360", lambda d: first(d)["sweep"].update(seam_azimuth=360.0)),
            ("are in degrees from 0 to 360", lambda d: first(d)["sweep"].update(seam_azimuth=-0.5)),
            ("are in degrees from 0 to 360", lambda d: first(d)["sweep"].update(mean_elevation=360.0)),
            ("are in degrees from 0 to 360", lambda d: first(d)["sweep"].update(mean_elevation=-0.5)),
            ("does not hold the volumes the seed lists", lambda d: first(d).update(sha256="0" * 64)),
            ("does not hold the volumes the seed lists", lambda d: first(d).update(bytes=first(d)["bytes"] + 1)),
            ("does not hold the volumes the seed lists", lambda d: first(d).update(bytes=float(first(d)["bytes"]))),
            ("does not hold the volumes the seed lists", lambda d: first(d).update(key="1999/01/01/KTLX/KTLX20000101_120000.gz")),
            ("does not hold the volumes the seed lists", lambda d: first(d).update(name="KTLX20000101_120500")),
            ("does not hold the volumes the seed lists", lambda d: d["volumes"].append(copy.deepcopy(first(d)))),
            ("does not hold the volumes the seed lists", lambda d: d["volumes"].clear()),
            ("does not hold the volumes the seed lists", lambda d: d["volumes"].insert(0, later(first(d)))),
            ("are of different events", lambda d: d.update(event="el-reno-2013")),
            ("does not give a radial by its azimuth", lambda d: d.update(radial_fields=["azimuth", "elevation", "time", "width"])),
            ("name different archives", lambda d: d["archive"].update(bucket="noaa-nexrad-level2")),
            ("does not carry the statement of the seed", lambda d: d.update(statement=d["statement"].replace("not the original", "the original"))),
        )
        written = WrittenFolder(self).with_cut()
        for words, change in cases:
            written.with_cut().rewrite(change)
            with self.subTest(words=words), self.assertRaisesRegex(ValueError, words):
                written.read()
        radar_track.judged(written.with_cut().read())
        # A sweep with a Nyquist velocity and a gate length just above zero is read, and so are numbers just below a million.
        written.with_cut().rewrite(lambda d: first(d)["sweep"].update(nyquist_ms=0.5, gate_m=1, seam_azimuth=0.0, mean_elevation=0.0,
                                                                     first_gate_m=-999_999))
        self.assertEqual((written.read().volumes[0].box.nyquist, written.read().volumes[0].box.gate_m), (0.5, 1))
        written.with_cut().rewrite(lambda d: first(d)["sweep"].update(gate_m=999_999.5))
        self.assertEqual(written.read().volumes[0].box.gate_m, 999_999.5)
        # A second volume after the first is read when the seed lists both, and so is a box that ends on the last radial kept.
        written.with_cut().rewrite(lambda d: d["volumes"].append(later(first(d))))
        written.list([declared(written.raw), declared(written.raw, "KTLX20000101_120500", "2000/01/01/KTLX/KTLX20000101_120500.gz")])
        self.assertEqual([volume.name for volume in written.read().volumes], [WRITTEN_NAME, "KTLX20000101_120500"])
        written.list([declared(written.raw)])
        written.with_cut().rewrite(lambda d: first(d)["box"].update(first_radial=372 - first(d)["box"]["radials"]))
        self.assertEqual(written.read().volumes[0].box.first_radial, 372 - len(written.read().volumes[0].box.azimuths))

    def test_a_time_of_the_extract_keeps_its_milliseconds(self):
        time = datetime.datetime(1999, 5, 3, 23, 16, 53, 7000, tzinfo=UTC)
        self.assertEqual(radar_track.stamp(time), "1999-05-03T23:16:53.007Z")
        self.assertEqual(radar_track.moment("1999-05-03T23:16:53.007Z"), time)
        for other in (time.replace(microsecond=7500), time.replace(tzinfo=None),
                      time.astimezone(datetime.timezone(datetime.timedelta(hours=-5)))):
            with self.subTest(other=other), self.assertRaisesRegex(ValueError, "in UTC and in whole milliseconds"):
                radar_track.stamp(other)
        for text in ("1999-05-03T23:16:53Z", "1999-05-03T23:16:53.0070Z", "1999-05-03T23:16:53.007", "1999-05-03T23:16:53.007Z ", 7):
            with self.subTest(text=text), self.assertRaisesRegex(ValueError, "has the form"):
                radar_track.moment(text)

    def test_a_seed_gives_every_number_of_the_method_and_no_other(self):
        seed = radar_track.read_json(ROOT / FOLDER / radar_track.SEED_NAME)
        self.assertEqual(radar_track.method_of(seed), rc.Method())
        for change in (lambda numbers: numbers.pop("floor_ms"), lambda numbers: numbers.update(ceiling_ms=90.0)):
            other = copy.deepcopy(seed)
            change(other["method"])
            with self.assertRaisesRegex(ValueError, "every number of the method and no other"):
                radar_track.method_of(other)


class SeedTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.seed = radar_track.read_json(ROOT / FOLDER / radar_track.SEED_NAME)
        cls.note = NOTE.read_text(encoding="utf-8")

    def flat(self):
        return re.sub(r"\s+", " ", self.note)

    def test_the_radar_stands_where_step_4_of_the_note_puts_it(self):
        radar = self.seed["radar"]
        self.assertIn(f"{radar['id']} stands at {radar['latitude']} N, {-radar['longitude']} W.", self.flat())
        self.assertIn(f"a site {radar['site_above_sea_level_m']} m above sea level and a feedhorn {radar['feedhorn_above_ground_m']} m above the ground",
                      self.flat())
        source = radar["source"]
        self.assertIn(f"`{source['key']}` | The position of the radar, which the 1999 files do not carry | {source['bytes']:,} bytes, "
                      f"SHA-256 `{source['sha256']}`, fetched at 02:45 UTC on December 26, 2026", self.flat())
        self.assertEqual(source["retrieved"], "2026-12-26T02:45Z")
        # The file stores the position in single precision, and the seed takes it to five decimals.
        stored = (source["stored_latitude"], source["stored_longitude"])
        self.assertEqual(stored, struct.unpack(">ff", struct.pack(">ff", *stored)))
        self.assertEqual(tuple(round(value, 5) for value in stored), (radar["latitude"], radar["longitude"]))
        self.assertIn(f"The file stores {stored[0]} and {stored[1]} in single precision, and the method takes them to five decimals.",
                      self.flat())

    def test_the_archive_is_the_one_the_note_lists(self):
        archive = self.seed["archive"]
        self.assertIn(f"bucket `{archive['source']['bucket']}`", self.flat())
        terms = archive["source"]["terms"]
        self.assertIn(f"]({terms['url']}) | The terms | {terms['bytes']:,} bytes, SHA-256 `{terms['sha256']}`, "
                      "fetched at 02:56 UTC on December 26, 2026", self.flat())
        self.assertEqual(terms["retrieved"], "2026-12-26T02:56Z")
        first, second = archive["listings"]
        self.assertIn(f"listings of the prefixes `{first['prefix']}` and `{second['prefix']}` | Which volumes exist | {first['bytes']:,} bytes, "
                      f"SHA-256 `{first['sha256']}`, {first['keys']} keys, and {second['bytes']:,} bytes, SHA-256 `{second['sha256']}`, "
                      f"{second['keys']} keys, both fetched at 02:38 UTC on December 26, 2026", self.flat())
        self.assertEqual(archive["source"]["retrieved"], "2026-12-26T02:38Z")

    def test_the_gaps_and_the_short_files_are_those_of_the_note(self):
        archive = self.seed["archive"]
        early, late = archive["gaps"]
        self.assertIn(f"The listing holds no KTLX volume between `{late['after']}` and `{late['before']}`, and none between "
                      f"`{early['after']}` and `{early['before']}`.", self.flat())
        first, second = archive["short_files"]
        self.assertIn(f"`{second['name']}`, the last before the later gap, holds {second['radials']} radials, a part of one sweep. "
                      f"`{first['name']}` holds {first['radials']} radials, also a part of one sweep", self.flat())
        self.assertEqual(late["after"], second["name"])

    def test_the_seed_lists_the_20_volumes_of_the_note(self):
        rows = VOLUME_ROW.findall(self.note)
        self.assertEqual(len(rows), 20)
        volumes = radar_track.listed(self.seed)
        self.assertEqual([(volume["name"], f"{volume['bytes']:,}", volume["sha256"]) for volume in volumes], [row[:3] for row in rows])
        for volume in volumes:
            name = volume["name"]
            self.assertEqual(volume["key"], f"{name[4:8]}/{name[8:10]}/{name[10:12]}/KTLX/{name}.gz")
        self.assertIn("Each object key is the volume name under its date prefix, such as `1999/05/03/KTLX/KTLX19990503_231633.gz`.",
                      self.flat())

    def test_the_statement_says_what_the_terms_of_the_archive_ask_for(self):
        statement = self.seed["archive"]["statement"]
        # The terms as the note quotes them from the registry page.
        self.assertIn('"NOAA requests attribution for the use or dissemination of unaltered NOAA data. However, it is not permissible '
                      'to state or imply endorsement by or affiliation with NOAA."', self.flat())
        self.assertIn('"If you modify NOAA data, you may not state or imply that it is original, unaltered NOAA data."', self.flat())
        self.assertIn("from the NOAA NEXRAD Level II archive", statement)
        self.assertIn("NEXRAD on AWS was accessed on December 26, 2026 from https://registry.opendata.aws/noaa-nexrad.", statement)
        self.assertIn("The extract is not the original, unaltered NOAA data.", statement)
        self.assertIn("No endorsement by NOAA or affiliation with NOAA is stated or implied.", statement)
        third = re.sub(r"\s+", " ", THIRD_PARTY.read_text(encoding="utf-8"))
        self.assertIn(f'is kept with this statement, which the file carries word for word. "{statement}"', third)
        self.assertNotIn('"', statement)


class KeptExtractTest(unittest.TestCase):
    """The extract the repository keeps, read with no volume present."""

    @classmethod
    def setUpClass(cls):
        cls.note = NOTE.read_text(encoding="utf-8")
        _, cls.track, cls.judged = kept()
        cls.path = ROOT / FOLDER / cls.track.seed["extract"]["file"]

    def test_the_extract_holds_the_20_volumes_of_the_note_with_the_times_of_their_sweeps(self):
        rows = VOLUME_ROW.findall(self.note)
        self.assertEqual(len(rows), 20)
        self.assertEqual([(volume.name, f"{volume.size:,}", volume.sha256, half_second(volume.box.start), half_second(volume.box.end))
                          for volume in self.track.volumes], rows)

    def test_the_kept_file_is_in_the_form_the_cutter_writes(self):
        raw = self.path.read_bytes()
        self.assertEqual(radar_track.dump_extract(json.loads(raw)).encode("utf-8"), raw)
        self.assertNotIn(b"\r", raw)

    def test_every_box_is_three_radials_and_twelve_gates_wider_than_the_corridor(self):
        for volume in self.track.volumes:
            with self.subTest(volume=volume.name):
                box = volume.box
                places = self.track.corridor.read(box).places
                rows, columns = [row for row, _ in places], [column for _, column in places]
                self.assertEqual((min(rows), max(rows)), (3, len(box.azimuths) - 4))
                self.assertEqual((min(columns), max(columns)), (12, len(box.stored[0]) - 13))

    def test_the_boxes_hold_the_gates_and_the_steps_the_note_states(self):
        flat = re.sub(r"\s+", " ", self.note)
        valid = [sum(byte > level2.RANGE_FOLDED for run in volume.box.stored for byte in run) for volume in self.track.volumes]
        self.assertIn(f"holds {min(valid):,} to {max(valid):,} valid gates, about 380,000 in all", flat)
        self.assertEqual(round(sum(valid), -4), 380_000)
        self.assertIn(f"the extract is a file of {len(self.path.read_bytes()):,} bytes", flat)
        plain, seams, two = [], [], []
        for volume in self.track.volumes:
            box = volume.box
            steps = [(after - before) % 360.0 for before, after in zip(box.azimuths, box.azimuths[1:])]
            for step, before, after in zip(steps, box.times, box.times[1:]):
                # The radial after a seam was recorded before the one in front of it.
                (seams if after < before else plain).append(step)
            two.extend(first + second for first, second in zip(steps, steps[1:]))
        limit = self.track.seed["extract"]["refused_step_degrees"]
        # The boxes hold the largest step of the 20 sweeps, and no two steps in a row of a box add up to less than the note says.
        self.assertEqual((f"{max(plain):.2f}", len(seams), f"{max(seams):.2f}", f"{min(two):.2f}"), ("1.10", 3, "1.41", "1.89"))
        # A seam is wider than a step by no more than the angle left out, so the limit lies above every seam these steps allow.
        self.assertLess(max(plain) + self.track.corridor.method.turn_left_out_degrees, limit)
        self.assertLess(limit, min(two))
        self.assertLess(limit, 1.80)
        for phrase in (f"two radials recorded one after the other are {limit} degrees or more apart",
                       "the largest step between two radials recorded one after the other is 1.10 degrees",
                       "which is the least a single missing radial could leave, is 1.80 degrees",
                       "Three of the boxes hold the seam of their sweep, and the widest of the three seams is 1.41 degrees",
                       f"The limit of {limit} degrees was chosen on these volumes",
                       f"A radial missing beside a seam can leave a seam below {limit} degrees",
                       "The cutter and the reader refuse a box that holds the seam of a sweep with no radial left out",
                       "It refuses a box whose seam does not lie between the two radials whose times the extract gives as the end and "
                       "the start of the sweep"):
            self.assertIn(phrase, flat)
        self.assertEqual(sorted({volume.radials_kept + volume.radials_left_out for volume in self.track.volumes}), [367, 368])
        self.assertEqual(sorted({volume.radials_left_out for volume in self.track.volumes}), [2, 3])
        self.assertIn("left out, two or three in each volume", flat)

    def test_every_pair_of_the_first_table_of_the_note_is_computed_from_the_extract(self):
        rows = PAIR_ROW.findall(self.note)
        self.assertEqual([row[0] for row in rows], [volume.name[4:] for volume in self.track.volumes])
        words = {rc.PLACED: "placed", rc.IN_DOUBT: "in doubt", rc.NOT_PLACED: "not placed"}
        for row, (volume, judgement) in zip(rows, self.judged):
            with self.subTest(volume=volume.name):
                own = judgement.placement
                farthest = ""
                if judgement.variants:
                    farthest = f"{max(variant.away_m for variant in judgement.variants):,.0f}"
                    if any(variant.below_floor for variant in judgement.variants):
                        farthest += ", and below the floor"
                self.assertEqual((half_second(own.time), f"{own.azimuth:.1f}", f"{own.range_m / 1000:.2f}", f"{own.height_m:,.0f}",
                                  f"{own.beam_height_m:,.0f}", f"{own.beam_width_m:,.0f}", f"{own.apart_m:,.0f}",
                                  f"{own.difference:.1f}", farthest, words[judgement.result]), row[1:])

    def test_the_sweeps_end_as_the_note_counts_them(self):
        results = [judgement.result for _, judgement in self.judged]
        self.assertEqual((results.count(rc.PLACED), results.count(rc.IN_DOUBT), results.count(rc.NOT_PLACED)), (12, 5, 3))
        self.assertIn("Seventeen sweeps have a pair above the floor. Twelve of them are placed and five are in doubt. Three sweeps are not placed.",
                      re.sub(r"\s+", " ", self.note))
        for _, judgement in self.judged:
            self.assertEqual(len(judgement.variants), 0 if judgement.result == rc.NOT_PLACED else 3)


@unittest.skipUnless(os.environ.get("ATLAS_LEVEL2_VOLUMES"), "ATLAS_LEVEL2_VOLUMES names no directory with the 20 KTLX volumes of the note")
class ArchivedVolumesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.directory = Path(os.environ["ATLAS_LEVEL2_VOLUMES"])
        cls.seed = radar_track.read_json(ROOT / FOLDER / radar_track.SEED_NAME)

    def test_the_extract_is_what_the_volumes_give(self):
        self.assertTrue(self.directory.is_dir(), "ATLAS_LEVEL2_VOLUMES does not name a directory")
        kept = (ROOT / FOLDER / self.seed["extract"]["file"]).read_bytes()
        frame = radar_track.frame_of(Placement(ROOT))
        with tempfile.TemporaryDirectory() as base:
            folder = Path(base)
            # The folder holds the seed and no extract.
            shutil.copy(ROOT / FOLDER / radar_track.SEED_NAME, folder / radar_track.SEED_NAME)
            radar_track.cut_extract(folder, frame, self.directory)
            self.assertEqual((folder / self.seed["extract"]["file"]).read_bytes(), kept)

    def test_the_sweeps_are_recorded_in_the_steps_the_note_states(self):
        largest, least = [], []
        for entry in radar_track.listed(self.seed):
            recorded = rc.lowest_doppler_sweep(level2.read_volume((self.directory / f"{entry['name']}.gz").read_bytes()))
            steps = [(after.azimuth - before.azimuth) % 360.0 for before, after in zip(recorded, recorded[1:])]
            largest.append(max(steps))
            least.append(min(first + second for first, second in zip(steps, steps[1:])))
        # 25 coded steps at the most between two radials, and 41 at the least over two steps in a row.
        self.assertEqual((max(largest), min(least)), (25 * STEP, 41 * STEP))
        self.assertEqual((f"{max(largest):.2f}", f"{min(least):.2f}"), ("1.10", "1.80"))
        limit = self.seed["extract"]["refused_step_degrees"]
        self.assertLess(max(largest) + self.seed["method"]["turn_left_out_degrees"], limit)
        self.assertLess(limit, min(least))

    def test_the_2025_file_stores_the_position_of_the_seed(self):
        source = self.seed["radar"]["source"]
        path = self.directory / source["key"].rsplit("/", 1)[-1]
        if not path.is_file():
            self.skipTest("The directory holds no copy of the 2025 file")
        raw = path.read_bytes()
        self.assertEqual((len(raw), hashlib.sha256(raw).hexdigest()), (source["bytes"], source["sha256"]))
        # After the 24 bytes of the volume header, each record is a size of four bytes and a bzip2 stream.
        at, block = 24, b""
        while b"RVOL" not in block:
            size = abs(struct.unpack(">i", raw[at:at + 4])[0])
            block = bz2.decompress(raw[at + 4:at + 4 + size])
            at += 4 + size
        # The volume block: its name, a size and two version bytes, then the latitude, the longitude and the two heights.
        place = block.index(b"RVOL")
        latitude, longitude, site, feedhorn = struct.unpack(">ffhH", block[place + 8:place + 20])
        radar = self.seed["radar"]
        self.assertEqual((latitude, longitude), (source["stored_latitude"], source["stored_longitude"]))
        self.assertEqual((site, feedhorn), (radar["site_above_sea_level_m"], radar["feedhorn_above_ground_m"]))


if __name__ == "__main__":
    unittest.main()
