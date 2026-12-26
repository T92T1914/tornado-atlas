"""The record of the KTLX radar track, with every table computed again from the kept extract.

The record prints the 20 volumes, the box of each sweep, the pair of gates
the method finds in it, the center between them, the three variants and the
centers against the package. Each row here is computed from
`exhibits/bridge-creek-moore-1999/ktlx-lowest-sweeps.json` by the modules of
the build and compared with the row the record prints. No volume is read.
"""
import functools
import math
import struct
import unittest
from datetime import datetime, timedelta
from pathlib import Path

from atlas import level2, radar_couplet as rc
from atlas.outline_midline import inside
from atlas.survey_anchors import distance_at
from test_radar_track import kept

ROOT = Path(__file__).resolve().parents[1]
RECORD = ROOT / "research" / "bridge-creek-moore-radar-track-2026-12-26.md"
FIGURES = ROOT / "research" / "bridge-creek-moore-figures-2026-12-23.md"
NOTE = ROOT / "docs" / "bridge-creek-moore-radar-track.md"
WORDS = {rc.PLACED: "placed", rc.IN_DOUBT: "in doubt", rc.NOT_PLACED: "not placed"}
VARIANTS = ("diagonals_joined", "no_mending", "pair_limit")
COUNTS = {3: "three", 12: "twelve"}


def table_after(text, heading):
    """The body rows of the first table under a heading, as lists of cell text."""
    lines = text[text.index(heading):].splitlines()
    first = next(index for index, line in enumerate(lines) if line.startswith("|"))
    rows = []
    for line in lines[first + 2:]:
        if not line.startswith("|"):
            break
        rows.append([cell.strip() for cell in line.strip().strip("|").split("|")])
    return rows


def to_millisecond(time):
    """A time of day with its milliseconds, as the file records the time of a radial."""
    return time.strftime("%H:%M:%S.") + f"{time.microsecond // 1000:03d}"


def to_second(time):
    """A time of day rounded to the nearest second."""
    return (time + timedelta(milliseconds=500)).strftime("%H:%M:%S")


class Tables:
    """The tables of the record, computed from the kept extract and the package."""

    def __init__(self):
        self.placement, self.track, self.judged = kept()
        bundle = self.placement.bundle()
        self.clock = datetime.fromisoformat(self.placement.config["clock"]["start_utc"].replace("Z", "+00:00"))
        self.pins = [((datetime.fromisoformat(feature["properties"]["utc"].replace("Z", "+00:00")) - self.clock).total_seconds(),
                      feature["properties"]["along_m"])
                     for feature in bundle["geometry"]["features"] if feature["properties"]["role"] == "estimated_anchor_position"]
        # The marks of Figure 1 as the figure record prints them, in kilometers along the midline.
        self.marks = [float(row[3]) for row in table_after(FIGURES.read_text(encoding="utf-8"), "### The fifteen ticks")]

    def volumes(self):
        return [[f"`{volume.name}`", f"{volume.size:,}", f"`{volume.sha256}`",
                 f"{to_millisecond(volume.box.start)} to {to_millisecond(volume.box.end)}", str(volume.radials_kept),
                 str(volume.radials_left_out), f"{volume.box.seam_azimuth:.2f}", f"{volume.box.mean_elevation:.3f}",
                 f"{volume.box.nyquist:.2f}"] for volume in self.track.volumes]

    def boxes(self):
        rows = []
        for volume in self.track.volumes:
            box = volume.box
            gates = len(box.stored[0])
            near = box.first_gate_m + box.gate_m * box.first_gate
            seam = any(after < before for before, after in zip(box.times, box.times[1:]))
            rows.append([f"`{volume.name[4:]}`", str(box.first_radial), str(len(box.azimuths)),
                         f"{box.azimuths[0]:.2f} to {box.azimuths[-1]:.2f}", str(box.first_gate), str(gates),
                         f"{near / 1000:.3f} to {(near + box.gate_m * (gates - 1)) / 1000:.3f}",
                         f"{sum(byte > level2.RANGE_FOLDED for run in box.stored for byte in run):,}", "yes" if seam else "no"])
        return rows

    def pairs(self):
        rows = []
        for volume, judgement in self.judged:
            own = judgement.placement
            row = [f"`{volume.name[4:]}`"]
            for gate in (own.first, own.second):
                row += [f"{gate.azimuth:.2f}", f"{gate.slant_m / 1000:.3f}", to_millisecond(gate.time), f"{gate.stored:.1f}",
                        f"{gate.unfolded:.1f}"]
            rows.append(row + [f"{own.apart_m:,.0f}", f"{own.difference:.1f}"])
        return rows

    def centers(self):
        return [[f"`{volume.name[4:]}`", to_second(own.time), f"{-own.longitude:.5f}", f"{own.latitude:.5f}", f"{own.azimuth:.1f}",
                 f"{own.range_m / 1000:.2f}", f"{own.height_m:,.0f}", f"{own.beam_height_m:,.0f}", f"{own.beam_width_m:,.0f}",
                 str(own.gates_moved), str(own.passes), str(own.breaks_left), WORDS[judgement.result]]
                for volume, judgement in self.judged for own in (judgement.placement,)]

    def variants(self):
        rows = []
        for volume, judgement in self.judged:
            if not judgement.variants:
                continue
            row = [f"`{volume.name[4:]}`"]
            for variant in judgement.variants:
                other = variant.placement
                row += ["none", ""] if other is None else [f"{other.difference:.1f}", f"{variant.away_m:,.0f}"]
            away = [variant.away_m for variant in judgement.variants if variant.placement is not None]
            below = [variant.name for variant in judgement.variants if variant.below_floor]
            rows.append(row + [f"{max(away):,.0f}" if away else "", "yes" if below else "no", WORDS[judgement.result]])
        return rows

    def against(self, own):
        """A center on the midline of the package: meters along it, meters from it, inside the outline or not, and the marker."""
        x, y = self.placement.plane.to_xy(own.longitude, own.latitude)
        along, off = self.placement.midline.project((x, y))
        seconds = (own.time - self.clock).total_seconds()
        marker = distance_at(self.pins, seconds) if self.pins[0][0] <= seconds <= self.pins[-1][0] else None
        return along, off, inside(self.placement.midline.outline.ring, x, y), marker

    def positions(self):
        rows, marks = [], iter(self.marks)
        for volume, judgement in self.judged:
            if not judgement.variants:
                continue
            own = judgement.placement
            along, off, within, marker = self.against(own)
            # The fifteen marks belong, in order, to the fifteen sweeps from 23:31:55 to 00:42:29.
            mark = next(marks) if "19990503_233134" <= volume.name[4:] <= "19990504_004208" else None
            rows.append([to_second(own.time), WORDS[judgement.result], f"{along / 1000:.2f}",
                         f"{off:.0f}, {'inside' if within else 'outside'}",
                         "" if marker is None else f"{marker / 1000:.2f}", "" if marker is None else f"{(along - marker) / 1000:+.2f}",
                         "" if mark is None else f"{mark:.2f}", "" if mark is None else f"{along / 1000 - mark:+.2f}"])
        return rows

    def facts(self):
        """The numbers the prose of the record states, as it prints them."""
        valid = [sum(byte > level2.RANGE_FOLDED for run in volume.box.stored for byte in run) for volume in self.track.volumes]
        apart = [(judgement.placement.second.time - judgement.placement.first.time).total_seconds() for _, judgement in self.judged]
        widths = [judgement.placement.beam_width_m for _, judgement in self.judged if judgement.variants]
        return {"PIVOT": f"{self.track.corridor.pivot:.2f}", "VALID_LOW": f"{min(valid):,}", "VALID_HIGH": f"{max(valid):,}",
                "VALID_ALL": f"{sum(valid):,}", "APART_LOW": f"{min(apart):.3f}", "APART_HIGH": f"{max(apart):.3f}",
                "BEAM_LOW": f"{min(widths):,.0f}", "BEAM_HIGH": f"{max(widths):,.0f}"}


@functools.lru_cache(maxsize=None)
def tables():
    return Tables()


class RadarTrackRecordTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = RECORD.read_text(encoding="utf-8")
        cls.flat = " ".join(cls.text.split())
        cls.tables = tables()

    def test_each_table_of_the_record_is_computed_from_the_extract(self):
        for heading, rows in (("## The volumes", self.tables.volumes()), ("## The boxes", self.tables.boxes()),
                              ("## The pairs", self.tables.pairs()), ("## The centers", self.tables.centers()),
                              ("## The variants", self.tables.variants()),
                              ("## The centers against the package", self.tables.positions())):
            with self.subTest(heading=heading):
                printed = table_after(self.text, heading + "\n")
                self.assertEqual(len(printed), len(rows))
                for row, own in zip(printed, rows):
                    self.assertEqual(row, own)

    def test_the_record_holds_20_volumes_and_17_pairs_above_the_floor(self):
        self.assertEqual((len(self.tables.volumes()), len(self.tables.boxes()), len(self.tables.pairs()), len(self.tables.centers())),
                         (20, 20, 20, 20))
        self.assertEqual((len(self.tables.variants()), len(self.tables.positions())), (17, 17))
        self.assertEqual(len(self.tables.marks), 15)
        # The three variants stand in the order of the columns of their table.
        header = self.text[self.text.index("## The variants\n"):].split("\n| ---")[0].splitlines()[-1]
        self.assertLess(header.index("Diagonals joined"), header.index("No mending"))
        self.assertLess(header.index("No mending"), header.index("Pair limit of 1,400 m"))
        for _, judgement in self.tables.judged:
            if judgement.variants:
                self.assertEqual(tuple(variant.name for variant in judgement.variants), VARIANTS)

    def test_the_prose_states_the_numbers_the_extract_gives(self):
        facts = self.tables.facts()
        for sentence in (f"in order of azimuth from {facts['PIVOT']} degrees",
                         f"The boxes hold {facts['VALID_LOW']} to {facts['VALID_HIGH']} valid gates, {facts['VALID_ALL']} in all",
                         f"were recorded {facts['APART_LOW']} to {facts['APART_HIGH']} seconds apart",
                         f"is {facts['BEAM_LOW']} to {facts['BEAM_HIGH']} m from side to side",
                         "Three boxes hold the seam of their sweep", "12 are placed, five are in doubt and three are not placed",
                         "a slant range of -375 m, in steps of 250 m", "The radar is placed at 35.33336 N, 97.27776 W",
                         "The volumes from `KTLX19990504_000227` on are of May 4"):
            self.assertIn(sentence, self.flat)
        results = [judgement.result for _, judgement in self.tables.judged]
        self.assertEqual((results.count(rc.PLACED), results.count(rc.IN_DOUBT), results.count(rc.NOT_PLACED)), (12, 5, 3))
        self.assertEqual(sum(row[-1] == "yes" for row in self.tables.boxes()), 3)
        self.assertEqual({(volume.box.first_gate_m, volume.box.gate_m) for volume in self.tables.track.volumes}, {(-375, 250)})
        radar = self.tables.track.seed["radar"]
        self.assertEqual((radar["latitude"], radar["longitude"]), (35.33336, -97.27776))
        self.assertEqual([volume.name for volume in self.tables.track.volumes if volume.box.start.day == 4][0], "KTLX19990504_000227")

    def test_the_prose_states_the_numbers_of_the_method_and_the_time_of_the_fetch(self):
        method, seed = self.tables.track.corridor.method, self.tables.track.seed
        self.assertEqual(method, rc.Method(**seed["method"]))
        self.assertEqual(method.turn_left_out_degrees, 0.5)
        fetched = datetime.strptime(seed["archive"]["source"]["retrieved"], "%Y-%m-%dT%H:%MZ")
        for sentence in ("the antenna is back within half a degree of its first azimuth",
                         f"or within {method.margin_m:,.0f} m of it, and {COUNTS[method.box_radials]} radials and "
                         f"{COUNTS[method.box_gates]} gates more on each side",
                         f"less than {method.pair_limit_m:,.0f} m apart",
                         f"A difference below {method.floor_ms:.0f} m per second is below the floor of step 12",
                         f"range times {method.beam_degrees} degrees from top to bottom and times {method.effective_beam_degrees} degrees "
                         "from side to side",
                         f"and with a pair limit of {method.doubt_pair_limit_m:,.0f} m",
                         f"lies more than {method.doubt_m:,.0f} m from the center of the method",
                         f"Pair limit of {method.doubt_pair_limit_m:,.0f} m, m per second",
                         f"all 20 were fetched at {fetched:%H:%M} UTC on {fetched:%B} {fetched.day}, {fetched.year}",
                         f"objects of the bucket `{seed['archive']['source']['bucket']}`",
                         "A velocity difference is a property of the pair under this rule. It is not a wind of the tornado.",
                         "Only a placed sweep gives a radar point.", "Both counts start at zero."):
            self.assertIn(sentence, self.flat)
        # A cell of a difference is rounded from the whole value, and some stand 0.01 from the difference of the two cells beside them.
        rows = self.tables.positions()
        beside = [row[0] for row in rows if row[5] and f"{float(row[2]) - float(row[4]):+.2f}" != row[5]]
        self.assertTrue(beside)
        self.assertTrue(all(abs(float(row[2]) - float(row[4]) - float(row[5])) < 0.0101 for row in rows if row[5]))
        self.assertIn("so a difference can stand 0.01 from that of the two cells printed beside it", self.flat)
        # The first sweep comes before the clock of the replay and has no marker, and the first two come before the first mark.
        self.assertEqual(([row[0] for row in rows if not row[4]], [row[0] for row in rows if not row[6]]),
                         ([rows[0][0]], [rows[0][0], rows[1][0]]))
        self.assertIn(f"The sweep of {rows[0][0]} comes before the clock of the replay starts and has no marker. It and the sweep of "
                      f"{rows[1][0]} come before the first mark and have none.", self.flat)
        self.assertIn("followed by the word inside when the center lies inside the published outline and by outside when it does not",
                      self.flat)

    def test_the_six_cells_that_changed_follow_from_the_place_of_the_radar_and_a_second_rounding(self):
        rows = table_after(self.text, "## What changed from the trial\n")
        columns = {"From the midline, m": 3, "Marker at that second, km": 4}
        computed = {row[0]: row for row in self.tables.positions()}
        self.assertEqual([row[0] for row in rows], ["23:31:55", "23:42:02", "00:17:58", "00:22:52", "00:37:35", "00:42:29"])
        for time, column, trial, build in rows:
            with self.subTest(time=time):
                self.assertEqual(computed[time][columns[column]].split(",")[0], build)
                # Each cell moved by one in its last digit.
                self.assertEqual(round(abs(float(trial) - float(build)) * (100 if "." in build else 1)), 1)
        # The two values the trial used are those the seed gives as stored. They are values of single precision, and the
        # five decimals lie within one step of each.
        radar = self.tables.track.seed["radar"]
        trial = (radar["source"]["stored_latitude"], radar["source"]["stored_longitude"])
        steps = [2.0 ** (math.floor(math.log2(abs(value))) - 23) for value in trial]
        for value, own, step in zip(trial, (radar["latitude"], radar["longitude"]), steps):
            self.assertEqual(struct.unpack(">f", struct.pack(">f", value))[0], value)
            self.assertLess(abs(value - own), step)
        apart, bearing = rc.geodesic(radar["latitude"], radar["longitude"], *trial)
        self.assertTrue(292.5 < bearing < 337.5)
        # Every center moved with the radar gives the distance from the midline that the trial printed, for all 17 rows.
        plane, midline = self.tables.placement.plane, self.tables.placement.midline
        there, here = plane.to_xy(trial[1], trial[0]), plane.to_xy(radar["longitude"], radar["latitude"])
        printed = {time: trial_cell for time, column, trial_cell, _ in rows if column == "From the midline, m"}
        self.assertEqual(len(printed), 5)
        centers = [judgement.placement for _, judgement in self.tables.judged if judgement.variants]
        for own, row in zip(centers, self.tables.positions()):
            x, y = plane.to_xy(own.longitude, own.latitude)
            _, off = midline.project((x + there[0] - here[0], y + there[1] - here[1]))
            # The trial kept a tenth of a meter in its record and rounded that for its table.
            self.assertEqual(f"{round(off, 1):.0f}", printed.get(row[0], row[3].split(",")[0]), row[0])
        # A marker rounded to a tenth of a meter and then to the table gives the cell of the trial.
        along, _, _, marker = self.tables.against(next(judgement.placement for volume, judgement in self.tables.judged
                                                       if volume.name == "KTLX19990504_001721"))
        marked = [row for row in rows if row[1] == "Marker at that second, km"]
        self.assertEqual(len(marked), 1)
        self.assertEqual([marked[0][0], f"{round(marker, 1) / 1000:.2f}", f"{marker / 1000:.2f}"], [marked[0][0], *marked[0][2:]])
        self.assertEqual(to_second(next(judgement.placement for volume, judgement in self.tables.judged
                                        if volume.name == "KTLX19990504_001721").time), marked[0][0])
        for sentence in (f"{trial[0]} N and {-trial[1]} W", f"The two places are {apart:.2f} m apart, with the place of the trial to the northwest",
                         f"in steps of {steps[0]:.7f} degrees of latitude and {steps[1]:.7f} degrees of longitude",
                         "the trial rounded it twice, to a tenth of a meter"):
            self.assertIn(sentence, self.flat)
        # The paragraph of the note names the same six cells and the same distance.
        note = " ".join(NOTE.read_text(encoding="utf-8").split())
        times = [time for time, column, _, _ in rows if column == "From the midline, m"]
        self.assertIn(f"Six cells changed by one in the last digit. Five are distances from the midline, at {', '.join(times[:-1])} and "
                      f"{times[-1]}.", note)
        self.assertIn(f"the build places it at the five decimals of step 4, which is {apart:.2f} m away. The sixth is the marker at "
                      f"{marked[0][0]}, which the trial had rounded twice.", note)

    def test_the_second_table_of_the_note_is_the_one_the_record_computes(self):
        note = NOTE.read_text(encoding="utf-8")
        self.assertEqual(table_after(note, "The second table sets the 17 centers against the package."), self.tables.positions())

    def test_what_the_note_says_of_the_placed_points_follows_from_the_table(self):
        note = " ".join(NOTE.read_text(encoding="utf-8").split())
        placed = [row for row in self.tables.positions() if row[1] == "placed"]
        self.assertEqual((len(placed), sum(row[3].endswith("inside") for row in placed)), (12, 8))
        farthest = max(placed, key=lambda row: int(row[3].split(",")[0]))
        self.assertIn(f"The farthest from the midline is {farthest[3].split(',')[0]} m from it, at {farthest[0]}.", note)
        first = self.tables.positions()[0]
        self.assertEqual(first[4], "")
        self.assertIn(f"The point of {first[0]} comes before the clock of the replay starts. It lies {first[2]} km along the midline and "
                      f"{first[3].split(',')[0]} m to one side of it", note)
        clocked = [(row[0], float(row[5])) for row in placed if row[5]]
        early = [gap for time, gap in clocked if time > "12:00:00"]
        late = [gap for time, gap in clocked if time < "12:00:00"]
        self.assertEqual((len(clocked), len(early), len(late)), (11, 5, 6))
        self.assertTrue(all(gap > 0 for gap in early) and all(gap < 0 for gap in late))
        self.assertIn(f"They run from {-min(late):.2f} km behind the marker to {max(early):.2f} km ahead of it. The five before 00:00 are all "
                      f"ahead of the marker, by {min(early):.2f} to {max(early):.2f} km. The six after 00:00 are all behind it, by "
                      f"{-max(late):.2f} to {-min(late):.2f} km.", note)
        marked = [(row[0], float(row[7])) for row in placed if row[7]]
        beyond = [(time, gap) for time, gap in marked if abs(gap) > 0.61]
        self.assertEqual((len(marked), len(beyond)), (11, 1))
        self.assertEqual(max(abs(gap) for time, gap in marked if (time, gap) not in beyond), 0.61)
        self.assertIn(f"Ten of them lie within 0.61 km of their marks along the midline. The point of {beyond[0][0]} lies "
                      f"{beyond[0][1]:.2f} km beyond its mark", note)


if __name__ == "__main__":
    unittest.main()
