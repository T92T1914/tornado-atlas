"""The radar couplet placement on sweeps written here. Nothing in them is a radar observation.

Each written sweep holds a wind whose answer is known. The wind is laid out
on a flat plane around the radar, with the slant range of a gate as its
distance, then folded at the Nyquist velocity and stored in steps of half a
meter per second. The flat plane is not the geometry of the method, and the
two differ by a few meters at the ranges used here. The geodesic is checked
against straight lines through the Earth and against the arc of a meridian,
neither of which uses its formulas. Two more tests read archived volumes
where a directory holds them, and one of them compares every pair with the
design note.
"""
import datetime
import hashlib
import math
import os
import re
import unittest
from pathlib import Path

from atlas import level2, radar_couplet as rc
from atlas.bridge_creek_moore import Placement
from atlas.outline_midline import WGS84_A, WGS84_E2, Plane, inside, point_to_line

ROOT = Path(__file__).resolve().parents[1]
NOTE = ROOT / "docs" / "bridge-creek-moore-radar-track.md"
PAIR_ROW = re.compile(
    r"^\| `(\d{8}_\d{6})` \| (\d\d:\d\d:\d\d) \| ([\d.]+) \| ([\d.]+) \| ([\d,]+) \| ([\d,]+) \| ([\d,]+) \| ([\d,]+) \| ([\d.]+) \| "
    r"([^|]*) \| (placed|in doubt|not placed) \|$", re.MULTILINE)
VOLUME_ROW = re.compile(r"^\| `KTLX(\d{8}_\d{6})` \| [\d,]+ \| `([0-9a-f]{64})` \|", re.MULTILINE)
UTC = datetime.timezone.utc
# KTLX as step 4 of the design note gives it.
RADAR = rc.Radar(35.33336, -97.27776)
WEST = [(-97.665, 35.300), (-97.555, 35.300), (-97.555, 35.330), (-97.665, 35.330), (-97.665, 35.300)]
WEST_PLANE = Plane(-97.61, 35.315)
NORTH = [(-97.300, 35.580), (-97.250, 35.580), (-97.250, 35.640), (-97.300, 35.640), (-97.300, 35.580)]
NORTH_PLANE = Plane(-97.275, 35.610)
NYQUIST, INTERVAL = 2610, 5220
STEP = 0.985
GATES = 200
FIRST_GATE_M, GATE_M = -375, 250
CENTER = (266.2, 30300.0)
# A steady wind of 10 m per second that blows across the radial through the center, so it adds nothing along it.
FLOW = (-0.66, 9.98)
START = datetime.datetime(2000, 1, 1, 12, 0, 0, tzinfo=UTC)


def ecef(latitude, longitude):
    """A point of the WGS84 ellipsoid in meters from the center of the Earth."""
    phi, lam = math.radians(latitude), math.radians(longitude)
    normal = WGS84_A / math.sqrt(1 - WGS84_E2 * math.sin(phi) ** 2)
    return (normal * math.cos(phi) * math.cos(lam), normal * math.cos(phi) * math.sin(lam), normal * (1 - WGS84_E2) * math.sin(phi))


def seen_from(here, there):
    """East, north and up of one point of the ellipsoid as another sees it, along a straight line through the Earth."""
    phi, lam = math.radians(here[0]), math.radians(here[1])
    dx, dy, dz = (b - a for a, b in zip(ecef(*here), ecef(*there)))
    return (-math.sin(lam) * dx + math.cos(lam) * dy,
            -math.sin(phi) * math.cos(lam) * dx - math.sin(phi) * math.sin(lam) * dy + math.cos(phi) * dz,
            math.cos(phi) * math.cos(lam) * dx + math.cos(phi) * math.sin(lam) * dy + math.sin(phi) * dz)


def curvature_radii(latitude):
    """The radius of curvature of the ellipsoid along the meridian and across it, in meters."""
    sine = math.sin(math.radians(latitude))
    return WGS84_A * (1 - WGS84_E2) / (1 - WGS84_E2 * sine * sine) ** 1.5, WGS84_A / math.sqrt(1 - WGS84_E2 * sine * sine)


def meridian_arc(south, north, steps=2000):
    """The length of a meridian between two latitudes, by Simpson's rule over the radius of curvature."""
    width = math.radians(north - south) / steps
    total = 0.0
    for step in range(steps + 1):
        weight = 1 if step in (0, steps) else 4 if step % 2 else 2
        total += weight * curvature_radii(south + (north - south) * step / steps)[0]
    return total * width / 3


def vortex(center, peak, core):
    """A wind that turns against the clock seen from above, greatest at the edge of a core and falling off outside it."""
    cx, cy = center[1] * math.sin(math.radians(center[0])), center[1] * math.cos(math.radians(center[0]))

    def wind(x, y):
        dx, dy = x - cx, y - cy
        distance = math.hypot(dx, dy)
        if distance == 0:
            return 0.0, 0.0
        speed = peak * distance / core if distance <= core else peak * core / distance
        return -speed * dy / distance, speed * dx / distance
    return wind


def together(*winds):
    def wind(x, y):
        parts = [one(x, y) for one in winds]
        return sum(part[0] for part in parts), sum(part[1] for part in parts)
    return wind


def steady(u, v):
    return lambda x, y: (u, v)


def beyond(line_y, u, v):
    """A second steady wind added south of a line that runs east and west, with nothing between the two sides."""
    return lambda x, y: (u, v) if y < line_y else (0.0, 0.0)


class Written:
    """One sweep written from a wind, with the count of whole intervals the folding took out of each gate."""

    def __init__(self, wind, seam, *, radials=367, nyquist=26.1):
        self.radials, self.folds, self.index = [], {}, {}
        for number in range(radials):
            azimuth = (seam + number * STEP) % 360.0
            sine, cosine = math.sin(math.radians(azimuth)), math.cos(math.radians(azimuth))
            stored = bytearray(GATES)
            for gate in range(GATES):
                slant = FIRST_GATE_M + GATE_M * gate
                if slant <= 0:
                    continue
                u, v = wind(slant * sine, slant * cosine)
                velocity = u * sine + v * cosine
                folded = (velocity + nyquist) % (2 * nyquist) - nyquist
                stored[gate] = round(folded / 0.5) + 129
                self.folds[number, gate] = round((velocity - folded) / (2 * nyquist))
            self.index[azimuth] = number
            self.radials.append(level2.Radial(
                time=START + datetime.timedelta(milliseconds=51 * number), azimuth=azimuth, azimuth_number=number + 1,
                status=3 if number == 0 else 4 if number == radials - 1 else 1,
                elevation=0.483 if number % 2 else 0.439, elevation_number=2, unambiguous_range_km=230.0,
                surveillance_first_gate_m=0, surveillance_gate_m=1000, doppler_first_gate_m=FIRST_GATE_M,
                doppler_gate_m=GATE_M, velocity_resolution=2, volume_coverage_pattern=11, nyquist_velocity=nyquist,
                reflectivity=b"", velocity=bytes(stored), spectrum_width=bytes(GATES)))

    def store(self, number, gate, byte):
        radial = self.radials[number]
        stored = bytearray(radial.velocity)
        stored[gate] = byte
        self.radials[number] = radial._replace(velocity=bytes(stored))

    def nearest(self, azimuth):
        return min(range(len(self.radials)), key=lambda number: abs((self.radials[number].azimuth - azimuth + 180.0) % 360.0 - 180.0))

    def truth(self, box):
        """The velocity of every gate of a box before the folding, in hundredths of a meter per second. None where a gate has none."""
        values = []
        for azimuth, run in zip(box.azimuths, box.stored):
            number = self.index[azimuth]
            for gate, byte in enumerate(run, box.first_gate):
                values.append((byte - 129) * 50 + self.folds[number, gate] * INTERVAL if byte > 1 else None)
        return values


def gate_at(slant):
    return round((slant - FIRST_GATE_M) / GATE_M)


def turn(azimuth, other):
    return (azimuth - other + 180.0) % 360.0 - 180.0


class GeodesicTest(unittest.TestCase):
    def test_a_point_is_placed_where_a_straight_line_through_the_earth_puts_it(self):
        here = (RADAR.latitude, RADAR.longitude)
        meridian, normal = curvature_radii(RADAR.latitude)
        for azimuth in (0.0, 33.0, 90.0, 147.5, 180.0, 255.3, 270.0, 311.7):
            for distance in (250.0, 16500.0, 65000.0):
                with self.subTest(azimuth=azimuth, distance=distance):
                    latitude, longitude = rc.destination(*here, azimuth, distance)
                    east, north, up = seen_from(here, (latitude, longitude))
                    angle = math.radians(azimuth)
                    radius = 1 / (math.cos(angle) ** 2 / meridian + math.sin(angle) ** 2 / normal)
                    straight = math.sqrt(east * east + north * north + up * up)
                    self.assertAlmostEqual(2 * radius * math.asin(straight / (2 * radius)), distance, delta=0.01)
                    self.assertAlmostEqual(east * math.cos(angle) - north * math.sin(angle), 0.0, delta=0.01)
                    self.assertGreater(east * math.sin(angle) + north * math.cos(angle), 0.0)
                    length, bearing = rc.geodesic(*here, latitude, longitude)
                    self.assertAlmostEqual(length, distance, places=6)
                    self.assertAlmostEqual(turn(bearing, azimuth), 0.0, places=7)

    def test_a_meridian_and_the_equator_have_their_known_lengths(self):
        length, bearing = rc.geodesic(35.0, -97.0, 36.5, -97.0)
        self.assertAlmostEqual(length, meridian_arc(35.0, 36.5), places=4)
        self.assertEqual(bearing, 0.0)
        latitude, longitude = rc.destination(35.0, -97.0, 0.0, length)
        self.assertAlmostEqual(latitude, 36.5, places=10)
        self.assertAlmostEqual(longitude, -97.0, places=10)
        self.assertAlmostEqual(rc.geodesic(36.5, -97.0, 35.0, -97.0)[1], 180.0, places=9)
        length, bearing = rc.geodesic(0.0, 10.0, 0.0, 10.5)
        self.assertAlmostEqual(length, WGS84_A * math.radians(0.5), places=6)
        self.assertAlmostEqual(bearing, 90.0, places=9)
        latitude, longitude = rc.destination(0.0, 10.0, 270.0, WGS84_A * math.radians(0.5))
        self.assertAlmostEqual(latitude, 0.0, places=10)
        self.assertAlmostEqual(longitude, 9.5, places=10)
        # An azimuth toward the west is counted from north through east, up to 360 degrees.
        self.assertAlmostEqual(rc.geodesic(0.0, 10.0, 0.0, 9.5)[1], 270.0, places=9)
        self.assertAlmostEqual(rc.geodesic(35.0, -97.0, 35.2, -97.3)[1], 309.1, delta=0.2)
        self.assertAlmostEqual(rc.geodesic(90.0, 0.0, -90.0, 0.0)[0], 2 * meridian_arc(0.0, 90.0), places=3)

    def test_one_point_twice_is_no_distance_and_points_opposite_each_other_are_refused(self):
        self.assertEqual(rc.geodesic(35.0, -97.0, 35.0, -97.0), (0.0, 0.0))
        latitude, longitude = rc.destination(35.0, -97.0, 123.0, 0.0)
        self.assertAlmostEqual(latitude, 35.0, places=12)
        self.assertEqual(longitude, -97.0)
        with self.assertRaisesRegex(ValueError, "did not settle"):
            rc.geodesic(0.0, 0.0, 0.5, 179.7)

    def test_the_beam_follows_the_triangle_of_the_four_thirds_earth(self):
        radius = 4.0 / 3.0 * 6_371_000.0
        self.assertEqual(rc.beam(0.0, 0.5), (0.0, 0.0))
        for slant, elevation in ((250.0, 0.439), (17000.0, 0.483), (50000.0, 0.461), (65000.0, 0.439), (30000.0, 19.5)):
            with self.subTest(slant=slant, elevation=elevation):
                height, ground = rc.beam(slant, elevation)
                along, above = slant * math.cos(math.radians(elevation)), radius + slant * math.sin(math.radians(elevation))
                self.assertAlmostEqual(height, math.hypot(along, above) - radius, places=6)
                self.assertAlmostEqual(ground, radius * math.atan2(along, above), places=6)
        height, ground = rc.beam(50000.0, 0.461)
        self.assertAlmostEqual(height, 50000.0 * math.sin(math.radians(0.461)) + 50000.0 ** 2 / (2 * radius), delta=1.0)
        self.assertLess(ground, 50000.0)
        self.assertAlmostEqual(ground, 50000.0, delta=5.0)
        # With an Earth of its own radius and no elevation the beam rises by the square of the range over twice the radius.
        height, _ = rc.beam(50000.0, 0.0, rc.Method(earth_radius_m=6_000_000.0, earth_factor=1.0))
        self.assertAlmostEqual(height, 50000.0 ** 2 / 12_000_000.0, delta=0.01)


class OrderTest(unittest.TestCase):
    def radial(self, azimuth, number=0, **changes):
        fields = dict(time=START + datetime.timedelta(milliseconds=50 * number), azimuth=azimuth, azimuth_number=number + 1, status=1,
                      elevation=0.5, elevation_number=2, unambiguous_range_km=230.0, surveillance_first_gate_m=0,
                      surveillance_gate_m=1000, doppler_first_gate_m=FIRST_GATE_M, doppler_gate_m=GATE_M, velocity_resolution=2,
                      volume_coverage_pattern=11, nyquist_velocity=26.1, reflectivity=b"", velocity=bytes(4), spectrum_width=bytes(4))
        fields.update(changes)
        return level2.Radial(**fields)

    def test_a_radial_back_within_half_a_degree_of_the_first_azimuth_is_left_out_with_all_after_it(self):
        recorded = [self.radial(azimuth, number) for number, azimuth in enumerate((0.0, 100.0, 200.0, 300.0, 359.25, 359.5, 0.5))]
        sweep = rc.order(recorded, 0.0)
        self.assertEqual([radial.azimuth for radial in sweep.radials], [0.0, 100.0, 200.0, 300.0, 359.25])
        self.assertEqual((sweep.left_out, sweep.seam_azimuth), (2, 0.0))
        self.assertEqual((sweep.start, sweep.end), (recorded[0].time, recorded[4].time))
        wider = rc.order(recorded, 0.0, rc.Method(turn_left_out_degrees=1.0))
        self.assertEqual(([radial.azimuth for radial in wider.radials], wider.left_out), ([0.0, 100.0, 200.0, 300.0], 3))

    def test_the_radials_are_counted_from_the_pivot_and_the_seam_is_the_first_azimuth_recorded(self):
        recorded = [self.radial(azimuth, number) for number, azimuth in enumerate((250.0, 340.0, 70.0, 160.0, 249.0, 250.5))]
        sweep = rc.order(recorded, 100.0)
        self.assertEqual([radial.azimuth for radial in sweep.radials], [160.0, 249.0, 250.0, 340.0, 70.0])
        self.assertEqual((sweep.left_out, sweep.seam_azimuth), (1, 250.0))
        self.assertEqual((sweep.start, sweep.end), (recorded[0].time, recorded[4].time))

    def test_the_mean_elevation_is_that_of_the_radials_kept(self):
        recorded = [self.radial(azimuth, number, elevation=elevation) for number, (azimuth, elevation) in enumerate(
            ((0.0, 0.439), (120.0, 0.483), (240.0, 0.483), (359.75, 9.0)))]
        self.assertEqual(rc.order(recorded, 0.0).mean_elevation, math.fsum((0.439, 0.483, 0.483)) / 3)

    def test_a_sweep_the_method_cannot_read_is_refused(self):
        for recorded, message in (
                ([], "no radial"),
                ([self.radial(0.0), self.radial(350.0, 1), self.radial(340.0, 2)], "does not turn toward greater azimuth"),
                ([self.radial(0.0), self.radial(1.0, 1, nyquist_velocity=28.19)], "differ in their gates or in their Nyquist"),
                ([self.radial(0.0), self.radial(1.0, 1, velocity=bytes(5))], "differ in their gates or in their Nyquist"),
                ([self.radial(0.0), self.radial(1.0, 1, doppler_gate_m=1000)], "differ in their gates or in their Nyquist"),
                ([self.radial(0.0, velocity=b""), self.radial(1.0, 1, velocity=b"")], "no velocity the method can read"),
                ([self.radial(0.0, velocity_resolution=3), self.radial(1.0, 1, velocity_resolution=3)], "no velocity the method can read")):
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                rc.order(recorded, 0.0)

    def test_the_lowest_doppler_sweep_is_the_first_that_holds_velocity(self):
        radials = [self.radial(0.0, elevation_number=1, velocity=b""), self.radial(1.0, 1, elevation_number=3),
                   self.radial(2.0, 2, elevation_number=2), self.radial(3.0, 3, elevation_number=2)]
        volume = level2.Volume(name="", time=START, station=b"", size=0, sha256="", records=0, left_over_bytes=0,
                               radials=tuple(radials), other_messages={})
        self.assertEqual([one.azimuth for one in rc.lowest_doppler_sweep(volume)], [2.0, 3.0])
        with self.assertRaisesRegex(ValueError, "no sweep with velocity"):
            rc.lowest_doppler_sweep(volume._replace(radials=tuple(radials[:1])))


class UnfoldTest(unittest.TestCase):
    def test_whole_intervals_are_the_nearest_count_and_the_even_one_halfway(self):
        for difference, count in ((0, 0), (2609, 0), (2610, 0), (2611, 1), (7829, 1), (7830, 2), (7831, 2), (13050, 2), (13051, 3),
                                  (-2609, 0), (-2610, 0), (-2611, -1), (-7830, -2), (-7831, -2), (-13050, -2), (52200, 10)):
            with self.subTest(difference=difference):
                self.assertEqual(rc.whole_intervals(difference, INTERVAL), count)

    def test_two_gates_exactly_halfway_apart_are_left_as_they_are(self):
        self.assertEqual(rc.unfold([NYQUIST, 0], 2, INTERVAL)[0], [0, 0])
        self.assertEqual(rc.unfold([0, NYQUIST], 2, INTERVAL)[0], [0, 0])
        self.assertEqual(rc.unfold([NYQUIST + 50, 0], 2, INTERVAL)[0], [0, 1])

    def test_no_two_stored_values_of_the_volumes_lie_halfway_between_two_counts(self):
        # A byte above 1 stands for a velocity in steps of half a meter per second, and the volumes of the note
        # have Nyquist velocities of 26.10 and 28.19 m per second.
        differences = {(first - second) * 50 for first in range(2, 256) for second in range(2, 256)}
        for nyquist in (2610, 2819):
            self.assertFalse([difference for difference in differences if difference % (2 * nyquist) == nyquist])
        self.assertTrue([difference for difference in differences if difference % 5000 == 2500])

    def test_a_row_that_rises_through_the_nyquist_velocity_is_unfolded(self):
        counts, group = rc.unfold([0, 1000, 2000, 3000 - INTERVAL, 4000 - INTERVAL, None, 0], 7, INTERVAL)
        self.assertEqual(counts, [0, 0, 0, 1, 1, 0, 0])
        self.assertEqual(len(set(group[:5])), 1)
        self.assertEqual(len({group[0], group[5], group[6]}), 3)

    def test_a_group_is_moved_so_that_its_most_common_count_is_zero_and_the_lower_of_two(self):
        self.assertEqual(rc.unfold([0, -3000], 2, INTERVAL)[0], [0, 1])
        self.assertEqual(rc.unfold([-3000, 0], 2, INTERVAL)[0], [1, 0])
        self.assertEqual(rc.unfold([-3000, 0, 500], 3, INTERVAL)[0], [1, 0, 0])
        self.assertEqual(rc.unfold([-3000, -2800, 0], 3, INTERVAL)[0], [0, 0, -1])

    def test_between_equal_costs_the_edge_whose_first_gate_comes_first_is_taken(self):
        # Around the four gates the stored values rise by a whole interval, so one edge has to stay a break.
        # Three edges cost 1,500 each. The last of them by its first gate is the one left out.
        counts, group = rc.unfold([0, 1500, 4500 - INTERVAL, 3000 - INTERVAL], 2, INTERVAL)
        self.assertEqual(counts, [0, 0, 0, 1])
        self.assertEqual(len(set(group)), 1)

    def test_between_equal_costs_the_first_gate_decides_before_the_second(self):
        # Six gates on two radials. The edges from gate 0 to gate 3 and from gate 1 to gate 2 cost 2,000 each,
        # and they close one ring of gates around which the stored values rise by a whole interval. The edge
        # of gate 0 comes first by its first gate and last by its second. The one taken second stays a break.
        counts, group = rc.unfold([0, -20, 3200 - INTERVAL, 2000, 2400, 2800 - INTERVAL], 3, INTERVAL)
        self.assertEqual(counts, [0, 0, 1, 0, 0, 1])
        self.assertEqual(len(set(group)), 1)

    def test_between_equal_costs_and_one_first_gate_the_edge_whose_second_gate_comes_first_is_taken(self):
        # The two edges of the first gate cost 2,000 each and the two others 610. The edge to the gate
        # at greater range is taken and the edge to the next radial is left a break.
        counts, _ = rc.unfold([0, 2000, 3220 - INTERVAL, 2610 - INTERVAL], 2, INTERVAL)
        self.assertEqual(counts, [0, 0, 1, 1])

    def test_gates_across_a_diagonal_are_joined_only_where_the_rule_says_so(self):
        for values in ([0, None, None, -3000], [None, 0, -3000, None]):
            with self.subTest(values=values):
                counts, group = rc.unfold(values, 2, INTERVAL)
                self.assertEqual(counts, [0, 0, 0, 0])
                self.assertEqual(len(set(group)), 4)
                counts, group = rc.unfold(values, 2, INTERVAL, diagonals=True)
                first, second = (place for place, value in enumerate(values) if value is not None)
                self.assertEqual((counts[first], counts[second]), (0, 1))
                self.assertEqual(group[first], group[second])

    def test_gates_at_the_two_ends_of_neighboring_radials_are_not_neighbors(self):
        counts, group = rc.unfold([None, 0, -3000, None], 2, INTERVAL)
        self.assertEqual(counts, [0, 0, 0, 0])
        self.assertNotEqual(group[1], group[2])
        # With the diagonals joined, the first and the last gate of one radial are no neighbors either, and
        # the last gate of a radial is none of the first gate two radials on.
        for values in ([0, None, -3000, None, None, None], [None, None, 0, None, None, None, -3000, None, None]):
            with self.subTest(values=values):
                counts, group = rc.unfold(values, 3, INTERVAL, diagonals=True)
                self.assertEqual(counts, [0] * len(values))
                self.assertEqual(len(set(group)), len(values))


class MendTest(unittest.TestCase):
    def test_a_lone_gate_a_whole_interval_off_is_moved_back(self):
        field = [1000] * 9
        field[4] += INTERVAL
        self.assertEqual(rc.breaks(field, 3, NYQUIST), 8)
        self.assertEqual(rc.breaks_at(field, 3, 4, field[4], NYQUIST), 8)
        self.assertEqual(rc.breaks_at(field, 3, 0, field[0], NYQUIST), 1)
        mended, moved, passes = rc.mend(field, 3, NYQUIST, INTERVAL, 200)
        self.assertEqual((mended, moved, passes), ([1000] * 9, 1, 2))
        self.assertEqual(field[4], 1000 + INTERVAL)
        low = [1000] * 9
        low[4] -= INTERVAL
        self.assertEqual(rc.mend(low, 3, NYQUIST, INTERVAL, 200), ([1000] * 9, 1, 2))

    def test_a_difference_of_the_nyquist_velocity_itself_is_no_break(self):
        self.assertEqual(rc.breaks([0, NYQUIST], 2, NYQUIST), 0)
        self.assertEqual(rc.breaks([0, NYQUIST + 1], 2, NYQUIST), 1)
        self.assertEqual(rc.breaks([0, None, NYQUIST + 1], 3, NYQUIST), 0)
        self.assertEqual(rc.breaks([0, 0, 0, 5000], 2, NYQUIST), 3)

    def test_of_two_moves_with_equal_breaks_the_one_down_is_taken(self):
        field = [-5000, None, 5000,
                 -5000, 0, 5000,
                 -5000, None, 5000]
        mended, moved, passes = rc.mend(field, 3, NYQUIST, INTERVAL, 200)
        self.assertEqual(mended[4], -INTERVAL)
        self.assertEqual((moved, passes, rc.breaks(mended, 3, NYQUIST)), (1, 2, 3))

    def test_a_move_that_leaves_as_many_breaks_is_not_made(self):
        field = [0, 0, 5000, 5000]
        self.assertEqual(rc.mend(field, 4, NYQUIST, INTERVAL, 200), (field, 0, 1))
        # The same four gates on two radials are a fold, and every move there lowers the breaks.
        self.assertEqual(rc.mend(field, 2, NYQUIST, INTERVAL, 200), ([INTERVAL, INTERVAL, 5000, 5000], 2, 2))

    def test_a_gate_that_gains_its_break_during_a_pass_waits_for_the_next_pass(self):
        # The gate in the middle has five breaks and moves up in the first pass. Only then does the last gate
        # have a break. It had none when the pass began, so it moves in the second pass, and a third finds nothing.
        field = [5220, 5220, 5220,
                 5220, 0, None,
                 5220, None, 0]
        self.assertEqual(rc.breaks_at(field, 3, 8, 0, NYQUIST), 0)
        mended, moved, passes = rc.mend(field, 3, NYQUIST, INTERVAL, 200)
        self.assertEqual((mended, moved, passes), ([5220, 5220, 5220, 5220, 5220, None, 5220, None, 5220], 2, 3))

    def test_the_passes_stop_at_the_count_given(self):
        field = [1000] * 9
        field[4] += INTERVAL
        self.assertEqual(rc.mend(field, 3, NYQUIST, INTERVAL, 1), ([1000] * 9, 1, 1))


class CorridorTest(unittest.TestCase):
    def test_a_place_is_held_where_it_is_inside_the_ring_or_within_the_margin_of_it(self):
        # A ring with a notch narrower than the margin, a side longer than ten margins and a side shorter than the margin.
        ring = [(0.0, 0.0), (31000.0, 0.0), (31000.0, 9000.0), (16000.0, 9000.0), (15500.0, 2500.0), (15000.0, 9000.0),
                (400.0, 9000.0), (0.0, 8700.0), (0.0, 0.0)]
        plane = Plane(-97.61, 35.315)
        corridor = rc.Corridor(RADAR, plane, [plane.to_ll(x, y) for x, y in ring])
        held = 0
        for row in range(-20, 61):
            for column in range(-20, 121):
                x, y = column * 337.0 + 11.0, row * 289.0 - 7.0
                expected = inside(corridor.ring, x, y) or point_to_line((x, y), corridor.ring) <= 3000.0
                held += expected
                self.assertEqual(corridor.holds(x, y), expected, (x, y))
        self.assertGreater(held, 4000)
        self.assertLess(held, 9000)

    def test_the_published_outline_is_held_as_the_package_reads_it(self):
        package = Placement(ROOT)
        corridor = rc.Corridor(RADAR, package.plane, package.ring)
        xs, ys = [x for x, _ in corridor.ring], [y for _, y in corridor.ring]
        held = 0
        for row in range(41):
            for column in range(41):
                x = min(xs) - 5000.0 + (max(xs) - min(xs) + 10000.0) * column / 40
                y = min(ys) - 5000.0 + (max(ys) - min(ys) + 10000.0) * row / 40
                expected = inside(corridor.ring, x, y) or point_to_line((x, y), corridor.ring) <= 3000.0
                held += expected
                self.assertEqual(corridor.holds(x, y), expected, (x, y))
        self.assertGreater(held, 100)

    def test_the_pivot_lies_opposite_the_mean_bearing_of_the_outline(self):
        # The western ring lies 25 to 35 km from the radar and a little south of west. The northern one lies due north.
        self.assertAlmostEqual(rc.Corridor(RADAR, WEST_PLANE, WEST).pivot, 86.1, delta=0.1)
        self.assertAlmostEqual(rc.Corridor(RADAR, NORTH_PLANE, NORTH).pivot, 180.5, delta=0.1)

    def test_a_ring_that_is_not_closed_is_refused(self):
        with self.assertRaisesRegex(ValueError, "one closed ring"):
            rc.Corridor(RADAR, WEST_PLANE, WEST[:-1])

    def test_the_box_is_three_radials_and_twelve_gates_wider_than_the_corridor(self):
        corridor = rc.Corridor(RADAR, WEST_PLANE, WEST)
        written = Written(steady(*FLOW), 200.3)
        sweep = rc.order(written.radials, corridor.pivot)
        self.assertEqual((len(sweep.radials), sweep.left_out, sweep.seam_azimuth), (365, 2, 200.3))
        box = corridor.box(sweep)
        places = corridor.read(box).places
        rows, columns = sorted({row for row, _ in places}), sorted({column for _, column in places})
        self.assertEqual((rows[0], len(box.azimuths) - 1 - rows[-1]), (3, 3))
        self.assertEqual((columns[0], len(box.stored[0]) - 1 - columns[-1]), (12, 12))
        self.assertEqual(box.azimuths, tuple(radial.azimuth for radial in sweep.radials[box.first_radial:box.first_radial + len(box.azimuths)]))
        self.assertEqual(box.stored[0], sweep.radials[box.first_radial].velocity[box.first_gate:box.first_gate + len(box.stored[0])])
        self.assertEqual((box.first_gate_m, box.gate_m, box.nyquist, box.resolution), (FIRST_GATE_M, GATE_M, 26.1, 2))
        self.assertEqual((box.mean_elevation, box.seam_azimuth, box.start, box.end),
                         (sweep.mean_elevation, 200.3, sweep.start, sweep.end))
        # Every gate the corridor holds lies inside the ring or within 3,000 m of it, and its place is that of its range and azimuth.
        for (row, column), (x, y) in places.items():
            self.assertTrue(inside(corridor.ring, x, y) or point_to_line((x, y), corridor.ring) <= 3000.0)
            longitude, latitude = WEST_PLANE.to_ll(x, y)
            length, bearing = rc.geodesic(RADAR.latitude, RADAR.longitude, latitude, longitude)
            slant = FIRST_GATE_M + GATE_M * (box.first_gate + column)
            self.assertAlmostEqual(length, rc.beam(slant, box.mean_elevation)[1], places=5)
            self.assertAlmostEqual(turn(bearing, box.azimuths[row]), 0.0, places=7)

    def test_the_margin_and_the_widths_of_the_box_are_those_of_the_method_given(self):
        corridor = rc.Corridor(RADAR, WEST_PLANE, WEST, rc.Method(margin_m=1000.0, box_radials=1, box_gates=2))
        box = corridor.box(rc.order(Written(steady(*FLOW), 200.3).radials, corridor.pivot))
        places = corridor.read(box).places
        rows, columns = sorted({row for row, _ in places}), sorted({column for _, column in places})
        self.assertEqual((rows[0], len(box.azimuths) - 1 - rows[-1]), (1, 1))
        self.assertEqual((columns[0], len(box.stored[0]) - 1 - columns[-1]), (2, 2))
        outside = [point_to_line(place, corridor.ring) for place in places.values() if not inside(corridor.ring, *place)]
        self.assertTrue(900.0 < max(outside) <= 1000.0, max(outside))

    def test_no_gate_the_corridor_holds_is_left_out_before_it_is_asked(self):
        # The side of the first ring that faces the radar is 55 km long, and its nearest place lies far from
        # both of its ends. The second ring is the western one, and the third lies around the radar.
        tall = [(-97.60, 35.10), (-97.50, 35.10), (-97.50, 35.60), (-97.60, 35.60), (-97.60, 35.10)]
        around = [(-97.40, 35.25), (-97.20, 35.25), (-97.20, 35.40), (-97.40, 35.40), (-97.40, 35.25)]
        azimuths = (20.0, 95.0, 180.0, 225.0, 240.0, 255.0, 262.0, 266.0, 270.0, 274.0, 285.0, 300.0, 315.0)
        slants = [FIRST_GATE_M + GATE_M * gate for gate in range(GATES)]
        for ring, plane, least in ((tall, Plane(-97.55, 35.35), 300), (WEST, WEST_PLANE, 100), (around, Plane(-97.30, 35.325), 500)):
            with self.subTest(ring=ring[0]):
                corridor = rc.Corridor(RADAR, plane, ring)
                found = corridor.candidates(azimuths, [corridor.ground(slant, 0.461) for slant in slants])
                plain = {}
                for radial, azimuth in enumerate(azimuths):
                    for gate, slant in enumerate(slants):
                        if slant > 0:
                            latitude, longitude = rc.destination(RADAR.latitude, RADAR.longitude, azimuth, rc.beam(slant, 0.461)[1])
                            x, y = plane.to_xy(longitude, latitude)
                            if inside(corridor.ring, x, y) or point_to_line((x, y), corridor.ring) <= 3000.0:
                                plain[radial, gate] = (x, y)
                self.assertEqual(found, plain)
                self.assertGreater(len(plain), least)

    def test_a_box_stops_at_the_first_gate_and_no_gate_at_or_behind_the_radar_is_placed(self):
        around = [(-97.40, 35.25), (-97.20, 35.25), (-97.20, 35.40), (-97.40, 35.40), (-97.40, 35.25)]
        corridor = rc.Corridor(RADAR, Plane(-97.30, 35.325), around)
        self.assertEqual([corridor.ground(slant, 0.461) is None for slant in (-375.0, -125.0, 0.0, 125.0)], [True, True, True, False])
        with self.assertRaisesRegex(ValueError, "across the pivot"):
            corridor.box(rc.order(Written(steady(*FLOW), 10.0).radials, corridor.pivot))
        # The margin of this ring ends about 1.5 km short of the radar, so the box would begin before the first gate.
        near = [(-97.3800, 35.32), (-97.3273, 35.32), (-97.3273, 35.35), (-97.3800, 35.35), (-97.3800, 35.32)]
        corridor = rc.Corridor(RADAR, Plane(-97.35, 35.335), near)
        box = corridor.box(rc.order(Written(steady(*FLOW), 10.0).radials, corridor.pivot))
        nearest = min(column for _, column in corridor.read(box).places)
        self.assertEqual(box.first_gate, 0)
        self.assertTrue(2 <= nearest < 12, nearest)

    def test_a_box_the_method_cannot_read_is_refused(self):
        corridor = rc.Corridor(RADAR, WEST_PLANE, WEST)
        box = corridor.box(rc.order(Written(steady(*FLOW), 200.3).radials, corridor.pivot))
        with self.assertRaisesRegex(ValueError, "Unknown velocity resolution code 3"):
            corridor.read(box._replace(resolution=3))
        with self.assertRaisesRegex(ValueError, "differ in their gates"):
            corridor.read(box._replace(stored=box.stored[:-1] + (box.stored[-1][:-1],)))
        with self.assertRaisesRegex(ValueError, "differ in their gates"):
            corridor.read(box._replace(stored=box.stored[:-1]))

    def test_a_sweep_with_no_gate_in_the_corridor_is_refused(self):
        far = [(-99.00, 35.30), (-98.95, 35.30), (-98.95, 35.33), (-99.00, 35.33), (-99.00, 35.30)]
        corridor = rc.Corridor(RADAR, Plane(-98.975, 35.315), far)
        with self.assertRaisesRegex(ValueError, "No gate of the sweep lies in the corridor"):
            corridor.box(rc.order(Written(steady(*FLOW), 10.0).radials, corridor.pivot))


class WrittenSweepTest(unittest.TestCase):
    """The five sweeps the design note asks for, a corridor to the north and a pair across the seam."""

    @classmethod
    def setUpClass(cls):
        cls.corridor = rc.Corridor(RADAR, WEST_PLANE, WEST)
        cls.wind = staticmethod(together(vortex(CENTER, 35.0, 450.0), steady(*FLOW)))

    def judged(self, written, corridor=None):
        corridor = corridor or self.corridor
        box = corridor.box(rc.order(written.radials, corridor.pivot))
        return box, corridor.read(box), corridor.judge(box)

    def assert_center(self, placement, center=CENTER):
        """The center lies within one gate and one radial of the known one, and the pair has the known center between its gates."""
        self.assertLess(abs(placement.range_m - rc.beam(center[1], 0.461)[1]), GATE_M)
        self.assertLess(abs(turn(placement.azimuth, center[0])), STEP)
        self.assertLess(turn(placement.first.azimuth, center[0]), 0.0)
        self.assertGreater(turn(placement.second.azimuth, center[0]), 0.0)

    def plain_pair(self, reading, limit):
        """The pair of step 8 by a scan of every two candidate gates, with nothing left out to save work."""
        field, group, _, _ = reading.field(False, True)
        gates = [(row, column) for (row, column) in sorted(reading.places) if field[row * reading.columns + column] is not None]
        best, found = 0, None
        for index, (row, column) in enumerate(gates):
            first = row * reading.columns + column
            for other_row, other_column in gates[index + 1:]:
                second = other_row * reading.columns + other_column
                if (other_row > row and field[second] - field[first] > best and group[second] == group[first]
                        and math.dist(reading.places[row, column], reading.places[other_row, other_column]) < limit):
                    best, found = field[second] - field[first], (row, column, other_row, other_column)
        return found

    def assert_unfolded(self, written, box, reading):
        """Every gate of the box reads as it was before the folding."""
        field = reading.field(False, True)[0]
        self.assertEqual([place for place, (value, known) in enumerate(zip(field, written.truth(box))) if value != known], [])

    def test_a_circulation_folded_at_the_nyquist_velocity_is_placed_at_its_center(self):
        written = Written(self.wind, 200.3)
        box, reading, judged = self.judged(written)
        self.assertEqual(judged.result, rc.PLACED)
        own = judged.placement
        self.assert_center(own)
        self.assert_unfolded(written, box, reading)
        # The folding took a whole interval out of gates on both sides of the center, and the pair is read with it put back.
        folds = {written.folds[written.index[azimuth], box.first_gate + column]
                 for azimuth, run in zip(box.azimuths, box.stored) for column in range(len(run))}
        self.assertEqual(folds, {-1, 0, 1})
        self.assertGreater(own.difference, 2 * 26.1)
        self.assertLessEqual(own.difference, 2 * 35.0 + 0.5)
        self.assertNotEqual((own.first.stored, own.second.stored), (own.first.unfolded, own.second.unfolded))
        self.assertAlmostEqual(own.difference, own.second.unfolded - own.first.unfolded, places=9)
        self.assertLess(own.apart_m, 1850.0)
        self.assertEqual(own.time, own.first.time + (own.second.time - own.first.time) / 2)
        slant = (own.first.slant_m + own.second.slant_m) / 2
        self.assertAlmostEqual(own.beam_height_m, slant * math.radians(0.95), places=9)
        self.assertAlmostEqual(own.beam_width_m, slant * math.radians(1.25), places=9)
        self.assertIn(round(own.height_m, 3), {round(rc.beam(slant, elevation)[0], 3) for elevation in (0.439, 0.461, 0.483)})
        self.assertEqual([variant.name for variant in judged.variants], ["diagonals_joined", "no_mending", "pair_limit"])
        for variant in judged.variants:
            self.assertFalse(variant.below_floor)
            self.assertLessEqual(variant.away_m, 1000.0)
        # A scan of every two candidate gates takes the same pair under three limits.
        field, group, _, _ = reading.field(False, True)
        for limit in (1400.0, 1850.0, 4000.0):
            self.assertEqual(reading.pair(field, group, limit)[:4], self.plain_pair(reading, limit))

    def test_the_same_with_a_sharp_boundary_across_the_box_is_placed_at_its_center(self):
        # South of a line 2.5 km from the center the wind turns at once. From one gate to the next along a radial
        # the velocity then changes by about 20 m per second, which is less than the Nyquist velocity.
        line = CENTER[1] * math.cos(math.radians(CENTER[0])) - 2500.0
        written = Written(together(self.wind, beyond(line, -20.0, 10.0)), 200.3)
        box, reading, judged = self.judged(written)
        self.assertEqual(judged.result, rc.PLACED)
        self.assert_center(judged.placement)
        self.assert_unfolded(written, box, reading)
        known, jumps = written.truth(box), []
        for (row, column) in reading.places:
            if (row, column + 1) in reading.places:
                south = [(FIRST_GATE_M + GATE_M * (box.first_gate + gate)) * math.cos(math.radians(box.azimuths[row])) < line
                         for gate in (column, column + 1)]
                if south[0] != south[1]:
                    jumps.append(abs(known[row * reading.columns + column + 1] - known[row * reading.columns + column]))
        self.assertGreater(len(jumps), 3)
        self.assertGreater(min(jumps), 1700)
        self.assertLess(max(jumps), NYQUIST)

    def test_the_same_with_gates_below_threshold_is_placed_at_its_center(self):
        written = Written(self.wind, 200.3)
        middle, gate = written.nearest(CENTER[0]), gate_at(CENTER[1])
        # One gate in eleven has no velocity, and one in thirty is range folded. A block beside the center has none.
        for number in range(middle - 20, middle + 21):
            for column in range(gate - 60, gate + 61):
                if (number * 7 + column * 13) % 11 == 0:
                    written.store(number, column, 0)
                elif (number * 5 + column * 3) % 30 == 0:
                    written.store(number, column, 1)
        for number in range(middle - 2, middle + 1):
            for column in range(gate + 4, gate + 7):
                written.store(number, column, 0)
        # The gate in the middle of the block keeps a velocity, the lowest a byte can hold, and no neighbor has one.
        # With a gate past the center it would give the largest pair of the sweep if groups did not count.
        written.store(middle - 1, gate + 5, 2)
        box, reading, judged = self.judged(written)
        self.assertEqual(judged.result, rc.PLACED)
        own = judged.placement
        self.assert_center(own)
        row, column = box.azimuths.index(written.radials[middle - 1].azimuth), gate + 5 - box.first_gate
        lone = row * reading.columns + column
        field, group, _, _ = reading.field(False, True)
        self.assertEqual((field[lone], group.count(group[lone])), (-6350, 1))
        self.assertIn((row, column), reading.places)
        larger = [place for (other, far), place in reading.places.items()
                  if other > row and field[other * reading.columns + far] is not None
                  and field[other * reading.columns + far] - field[lone] > round(own.difference * 100)
                  and math.dist(reading.places[row, column], place) < 1850.0]
        self.assertTrue(larger)
        self.assertGreater(own.first.unfolded, -63.5)
        self.assert_unfolded(written, box, reading)
        self.assertGreater(sum(value is None for value in reading.values), 250)

    def test_the_same_with_the_seam_inside_the_box_is_placed_at_its_center(self):
        written = Written(self.wind, 258.1)
        box, reading, judged = self.judged(written)
        self.assertEqual(judged.result, rc.PLACED)
        self.assert_center(judged.placement)
        self.assert_unfolded(written, box, reading)
        self.assertEqual(box.seam_azimuth, 258.1)
        steps = [(after - before).total_seconds() for before, after in zip(box.times, box.times[1:])]
        self.assertEqual(sum(step < 0 for step in steps), 1)
        self.assertAlmostEqual(min(steps), -364 * 0.051, places=6)
        self.assertIn(258.1, box.azimuths)
        self.assertLess(abs(judged.placement.second.time - judged.placement.first.time).total_seconds(), 0.2)

    def test_a_pair_across_the_seam_stops_the_placement(self):
        written = Written(self.wind, CENTER[0] + 0.3)
        box = self.corridor.box(rc.order(written.radials, self.corridor.pivot))
        with self.assertRaisesRegex(rc.SeamError, "lies across its seam at 266.50 degrees"):
            self.corridor.judge(box)
        with self.assertRaises(rc.SeamError):
            self.corridor.place(box, pair_limit=1400.0)

    def test_a_field_with_no_circulation_is_not_placed(self):
        written = Written(steady(*FLOW), 200.3)
        box, reading, judged = self.judged(written)
        self.assertEqual((judged.result, judged.variants), (rc.NOT_PLACED, ()))
        self.assertGreater(judged.placement.difference, 0.0)
        self.assertLess(judged.placement.difference, 2.0)
        self.assert_unfolded(written, box, reading)
        calm = Written(steady(0.0, 0.0), 200.3)
        self.assertEqual(self.judged(calm)[2], rc.Judgement(rc.NOT_PLACED, None, ()))

    def test_a_circulation_below_the_floor_is_not_placed_and_keeps_its_pair(self):
        written = Written(together(vortex(CENTER, 19.0, 450.0), steady(*FLOW)), 200.3)
        _, _, judged = self.judged(written)
        self.assertEqual((judged.result, judged.variants), (rc.NOT_PLACED, ()))
        self.assertLess(judged.placement.difference, 40.0)
        self.assertGreater(judged.placement.difference, 25.0)
        self.assert_center(judged.placement)

    def test_a_corridor_to_the_north_is_not_split(self):
        center = (0.4, 30300.0)
        corridor = rc.Corridor(RADAR, NORTH_PLANE, NORTH)
        written = Written(together(vortex(center, 35.0, 450.0), steady(*FLOW)), 120.7)
        box, reading, judged = self.judged(written, corridor)
        self.assertEqual(judged.result, rc.PLACED)
        self.assert_center(judged.placement, center)
        self.assert_unfolded(written, box, reading)
        self.assertGreater(box.azimuths[0], 300.0)
        self.assertLess(box.azimuths[-1], 60.0)
        self.assertEqual(sum(after < before for before, after in zip(box.azimuths, box.azimuths[1:])), 1)


class DoubtTest(unittest.TestCase):
    """The floor and the doubt rule on boxes written gate by gate."""

    @classmethod
    def setUpClass(cls):
        cls.corridor = rc.Corridor(RADAR, WEST_PLANE, WEST)
        written = Written(steady(0.0, 0.0), 200.3)
        cls.box = cls.corridor.box(rc.order(written.radials, cls.corridor.pivot))
        cls.places = cls.corridor.read(cls.box).places

    def box_with(self, values):
        """The calm box with the velocity of some gates set, in meters per second, by radial and gate of the box."""
        stored = [bytearray(run) for run in self.box.stored]
        for (row, column), value in values.items():
            stored[row][column] = 0 if value is None else round(value / 0.5) + 129
        return self.box._replace(stored=tuple(bytes(run) for run in stored))

    def gate(self, row_offset=0, column_offset=0):
        rows = sorted({row for row, _ in self.places})
        row = rows[len(rows) // 2] + row_offset
        columns = sorted(column for one, column in self.places if one == row)
        return row, columns[len(columns) // 2] + column_offset

    def test_two_neighbors_further_apart_than_the_nyquist_velocity_are_joined_as_a_fold_and_the_mending_parts_them(self):
        (row, column), other = self.gate(), self.gate(1)
        self.assertEqual(other, (row + 1, column))
        judged = self.corridor.judge(self.box_with({(row, column): -20.0, other: 20.0}))
        own = judged.placement
        self.assertEqual((own.difference, own.gates_moved, own.passes, own.breaks_left), (40.0, 1, 2, 1))
        self.assertEqual((own.first.unfolded, own.second.unfolded), (-20.0, 20.0))
        # The tree takes the edge between the two before any edge to the calm gates around them, and reads 20 as -32.2.
        # Without the mending it stays there, the largest pair is 32.2, and the sweep is in doubt.
        unmended = judged.variants[1]
        self.assertEqual((unmended.name, unmended.placement.difference, unmended.below_floor), ("no_mending", 32.2, True))
        self.assertEqual((unmended.placement.first.stored, unmended.placement.first.unfolded), (20.0, -32.2))
        self.assertEqual((unmended.placement.gates_moved, unmended.placement.passes), (0, 0))
        self.assertEqual(judged.result, rc.IN_DOUBT)
        # A reading asked first for the field without the mending gives it unmended, before and after the mended one.
        fresh = self.corridor.read(self.box_with({(row, column): -20.0, other: 20.0}))
        asked = [fresh.field(False, mending)[2:] for mending in (False, True, False)]
        self.assertEqual(asked, [(0, 0), (1, 2), (0, 0)])

    def box_of(self, values):
        """A box in which only the gates given hold a velocity, in meters per second."""
        stored = [bytearray(len(run)) for run in self.box.stored]
        for (row, column), value in values.items():
            stored[row][column] = round(value / 0.5) + 129
        return self.box._replace(stored=tuple(bytes(run) for run in stored))

    def test_the_numbers_of_the_method_are_those_the_note_states(self):
        method = rc.Method()
        self.assertEqual(method, (6_371_000.0, 4.0 / 3.0, 0.5, 3000.0, 3, 12, 1850.0, 40.0, 1000.0, 1400.0, 0.95, 1.25, 200))
        note = " ".join(NOTE.read_text(encoding="utf-8").split())
        for phrase in (f"a radius of {method.earth_radius_m:,.0f} m", "an Earth of four thirds its radius",
                       "within half a degree of its first azimuth", f"within {method.margin_m:,.0f} m of it",
                       "three radials and twelve gates wider", f"less than {method.pair_limit_m:,.0f} m apart",
                       f"below {method.floor_ms:.0f} m per second", f"more than {method.doubt_m:,.0f} m from",
                       f"a pair limit of {method.doubt_pair_limit_m:,.0f} m", f"times {method.beam_degrees} degrees",
                       f"times {method.effective_beam_degrees} degrees", f"stops them at {method.mending_passes}"):
            self.assertIn(phrase, note)

    def test_each_number_of_the_method_given_is_the_one_a_placement_uses(self):
        (row, column) = self.gate()
        wide = self.box_with({(row, column): -25.0, (row + 3, column): 25.0})
        apart = math.dist(self.places[row, column], self.places[row + 3, column])

        def judged(box=wide, **numbers):
            return rc.Corridor(RADAR, WEST_PLANE, WEST, rc.Method(**numbers)).judge(box)

        # A pair exactly at the limit is no pair, under the method and under its third variant.
        self.assertEqual([judged(pair_limit_m=limit).placement.difference for limit in (apart, math.nextafter(apart, math.inf))], [25.0, 50.0])
        self.assertEqual([judged(doubt_pair_limit_m=limit).result for limit in (apart, math.nextafter(apart, math.inf))],
                         [rc.IN_DOUBT, rc.PLACED])
        self.assertEqual([judged(floor_ms=floor).result for floor in (50.0, 50.5)], [rc.IN_DOUBT, rc.NOT_PLACED])
        slant = FIRST_GATE_M + GATE_M * (self.box.first_gate + column)
        own = judged(beam_degrees=1.0, effective_beam_degrees=2.0).placement
        self.assertEqual((own.beam_height_m, own.beam_width_m), (slant * math.radians(1.0), slant * math.radians(2.0)))
        # A variant exactly as far away as the distance of the doubt rule leaves the sweep placed.
        values = {(row, column): -25.0, (row + 3, column): 25.0, (row + 1, column + 5): -20.0, (row + 3, column + 5): 20.0}
        away = judged(self.box_with(values)).variants[2].away_m
        self.assertGreater(away, 1000.0)
        self.assertEqual([judged(self.box_with(values), doubt_m=limit).result for limit in (math.nextafter(away, 0.0), away)],
                         [rc.IN_DOUBT, rc.PLACED])
        fold = self.box_with({(row, column): -20.0, (row + 1, column): 20.0})
        self.assertEqual([judged(fold, mending_passes=passes).placement.passes for passes in (1, 2, 3)], [1, 2, 2])

    def test_a_variant_that_finds_no_pair_puts_the_sweep_in_doubt(self):
        row = self.gate()[0]
        nearest = {one: min(column for other, column in self.places if other == one) for one in range(row, row + 5)}
        first, second = (row, nearest[row]), (row + 4, nearest[row + 4])
        # The two gates are the only gates of the corridor with a velocity. A chain of gates nearer the radar
        # than the corridor joins them into one group, and no gate of the chain is a candidate.
        around = min(nearest.values()) - 1
        values = {first: -25.0, second: 25.0}
        values.update({(row, column): -25.0 for column in range(around, nearest[row])})
        values.update({(row + 4, column): 25.0 for column in range(around, nearest[row + 4])})
        values.update({(row + step, around): -25.0 + 12.5 * step for step in (1, 2, 3)})
        self.assertGreaterEqual(around, 0)
        for place in values:
            self.assertEqual(place in self.places, place in (first, second), place)
        judged = self.corridor.judge(self.box_of(values))
        own = judged.placement
        self.assertEqual((own.difference, own.first.azimuth, own.second.azimuth, own.gates_moved, own.breaks_left),
                         (50.0, self.box.azimuths[row], self.box.azimuths[row + 4], 0, 0))
        self.assertTrue(1400.0 < own.apart_m < 1850.0, own.apart_m)
        self.assertEqual([(variant.away_m, variant.below_floor) for variant in judged.variants[:2]], [(0.0, False), (0.0, False)])
        self.assertEqual(judged.variants[2], rc.Variant("pair_limit", None, None, True))
        self.assertEqual(judged.result, rc.IN_DOUBT)
        # With the chain cut the two gates are groups of their own, and the sweep has no pair at all.
        del values[row + 2, around]
        self.assertEqual(self.corridor.judge(self.box_of(values)), rc.Judgement(rc.NOT_PLACED, None, ()))

    def test_the_height_takes_the_mean_of_the_elevations_of_the_two_radials(self):
        (row, column) = self.gate()
        own = self.corridor.judge(self.box_with({(row, column): -13.0, (row + 1, column): 13.0})).placement
        self.assertEqual((own.difference, own.first.azimuth, own.second.azimuth),
                         (26.0, self.box.azimuths[row], self.box.azimuths[row + 1]))
        low, high = sorted((self.box.elevations[row], self.box.elevations[row + 1]))
        self.assertEqual((low, high), (0.439, 0.483))
        slant = FIRST_GATE_M + GATE_M * (self.box.first_gate + column)
        self.assertEqual(own.height_m, rc.beam(slant, (low + high) / 2.0)[0])
        self.assertNotIn(own.height_m, (rc.beam(slant, low)[0], rc.beam(slant, high)[0], rc.beam(slant, self.box.mean_elevation)[0]))

    def test_a_pair_seven_gates_apart_in_range_is_found(self):
        (row, column) = self.gate(0, -4)
        for first, second in (((row, column), (row + 1, column + 7)), ((row, column + 7), (row + 1, column))):
            with self.subTest(first=first):
                self.assertIn(first, self.places)
                self.assertIn(second, self.places)
                own = self.corridor.read(self.box_with({first: -25.0, second: 25.0})).place()
                self.assertEqual(own.difference, 50.0)
                self.assertTrue(1750.0 < own.apart_m < 1850.0, own.apart_m)

    def test_a_difference_of_40_is_above_the_floor_and_one_of_39_5_is_below_it(self):
        (row, column) = self.gate()
        at_floor = self.corridor.judge(self.box_with({(row, column): -20.0, (row + 2, column): 20.0}))
        self.assertEqual((at_floor.result, at_floor.placement.difference), (rc.PLACED, 40.0))
        self.assertEqual([(variant.away_m, variant.below_floor) for variant in at_floor.variants], [(0.0, False)] * 3)
        below = self.corridor.judge(self.box_with({(row, column): -20.0, (row + 2, column): 19.5}))
        self.assertEqual((below.result, below.placement.difference, below.variants), (rc.NOT_PLACED, 39.5, ()))

    def test_the_center_the_time_and_the_height_lie_halfway_between_the_two_gates(self):
        (row, column) = self.gate()
        own = self.corridor.judge(self.box_with({(row, column): -20.0, (row + 2, column + 3): 20.0})).placement
        (ax, ay), (bx, by) = self.places[row, column], self.places[row + 2, column + 3]
        longitude, latitude = WEST_PLANE.to_ll((ax + bx) / 2, (ay + by) / 2)
        self.assertEqual((own.longitude, own.latitude), (longitude, latitude))
        self.assertEqual(own.apart_m, math.dist((ax, ay), (bx, by)))
        length, bearing = rc.geodesic(RADAR.latitude, RADAR.longitude, latitude, longitude)
        self.assertEqual((own.range_m, own.azimuth), (length, bearing))
        first, second = self.box.times[row], self.box.times[row + 2]
        self.assertEqual(own.time, first + (second - first) / 2)
        self.assertEqual((second - first).total_seconds(), 0.102)
        slant = FIRST_GATE_M + GATE_M * (self.box.first_gate + column + 1.5)
        self.assertEqual({self.box.elevations[row], self.box.elevations[row + 2], self.box.elevations[row + 1]}, {0.439, 0.483})
        self.assertEqual(own.height_m, rc.beam(slant, self.box.elevations[row])[0])
        self.assertEqual((own.beam_height_m, own.beam_width_m), (slant * math.radians(0.95), slant * math.radians(1.25)))
        self.assertEqual((own.first.slant_m, own.second.slant_m), (slant - 375.0, slant + 375.0))
        self.assertEqual((own.gates_moved, own.passes, own.breaks_left), (0, 1, 0))

    def test_the_greater_velocity_has_to_lie_at_the_greater_azimuth(self):
        (row, column) = self.gate()
        judged = self.corridor.judge(self.box_with({(row, column): 20.0, (row + 2, column): -20.0}))
        self.assertEqual((judged.result, judged.placement.difference), (rc.NOT_PLACED, 20.0))
        self.assertEqual((judged.placement.first.unfolded, judged.placement.second.unfolded), (0.0, 20.0))
        self.assertEqual(judged.placement.second.azimuth, self.box.azimuths[row])

    def test_two_gates_of_one_radial_are_no_pair(self):
        (row, column) = self.gate()
        judged = self.corridor.judge(self.box_with({(row, column): -20.0, (row, column + 2): 20.0}))
        self.assertEqual((judged.result, judged.placement.difference), (rc.NOT_PLACED, 20.0))
        self.assertNotEqual(judged.placement.first.azimuth, judged.placement.second.azimuth)

    def test_two_gates_of_different_groups_are_no_pair(self):
        (row, column) = self.gate()
        values = {(row, column): -20.0, (row + 2, column): 20.0}
        beside = [(1, 0), (-1, 0), (0, 1), (0, -1)]
        # With no neighbor in range or in azimuth the gate of 20 is a group of its own. The diagonals join it again.
        alone = dict(values)
        alone.update({(row + 2 + rows, column + columns): None for rows, columns in beside})
        reading = self.corridor.read(self.box_with(alone))
        self.assertEqual((reading.place().difference, reading.place(diagonals=True).difference), (20.0, 40.0))
        judged = self.corridor.judge(self.box_with(alone))
        self.assertEqual((judged.result, judged.placement.difference, judged.variants), (rc.NOT_PLACED, 20.0, ()))
        # With no neighbor across a diagonal either, it is alone under every rule.
        alone.update({(row + 2 + rows, column + columns): None for rows in (1, -1) for columns in (1, -1)})
        reading = self.corridor.read(self.box_with(alone))
        self.assertEqual((reading.place().difference, reading.place(diagonals=True).difference), (20.0, 20.0))

    def test_between_equal_differences_the_pair_whose_first_gate_comes_first_is_taken(self):
        (row, column) = self.gate()
        values = {(row, column): -20.0, (row + 2, column): 20.0, (row + 4, column + 12): -20.0, (row + 6, column + 12): 20.0,
                  (row, column - 12): -20.0, (row + 2, column - 12): 20.0, (row + 2, column - 11): 20.0}
        for place in values:
            self.assertIn(place, self.places)
        own = self.corridor.judge(self.box_with(values)).placement
        self.assertEqual(own.difference, 40.0)
        slant = FIRST_GATE_M + GATE_M * (self.box.first_gate + column - 12)
        self.assertEqual((own.first.azimuth, own.first.slant_m), (self.box.azimuths[row], slant))
        self.assertEqual((own.second.azimuth, own.second.slant_m), (self.box.azimuths[row + 2], slant))

    def test_a_later_pair_half_a_meter_per_second_larger_is_taken(self):
        (row, column) = self.gate()
        values = {(row, column - 12): -12.0, (row + 2, column - 12): 12.0, (row + 4, column + 12): -12.0, (row + 6, column + 12): 12.5}
        for place in values:
            self.assertIn(place, self.places)
        own = self.corridor.read(self.box_with(values)).place()
        self.assertEqual((own.difference, own.first.azimuth, own.second.unfolded), (24.5, self.box.azimuths[row + 4], 12.5))

    def test_a_pair_that_only_the_diagonals_join_puts_the_sweep_in_doubt(self):
        (row, column) = self.gate()
        # The pair of the method is 40 m per second, twelve gates nearer the radar. The gate of 21 has no neighbor
        # in range or in azimuth, so only the first variant reads it with the gate of -20 two radials before it.
        values = {(row, column - 12): -20.0, (row + 2, column - 12): 20.0, (row, column): -20.0, (row + 2, column): 21.0}
        values.update({(row + 2 + rows, column + columns): None for rows, columns in ((1, 0), (-1, 0), (0, 1), (0, -1))})
        judged = self.corridor.judge(self.box_with(values))
        slant = FIRST_GATE_M + GATE_M * (self.box.first_gate + column)
        self.assertEqual((judged.result, judged.placement.difference, judged.placement.first.slant_m), (rc.IN_DOUBT, 40.0, slant - 3000.0))
        joined = judged.variants[0]
        self.assertEqual((joined.name, joined.placement.difference, joined.placement.first.slant_m, joined.below_floor),
                         ("diagonals_joined", 41.0, slant, False))
        self.assertTrue(2900.0 < joined.away_m < 3100.0, joined.away_m)
        self.assertEqual([variant.away_m for variant in judged.variants[1:]], [0.0, 0.0])

    def test_a_pair_has_to_be_closer_than_the_limit_and_a_variant_takes_a_shorter_one(self):
        (row, column) = self.gate()
        # Three radials on, the two gates are about 1,560 m apart: inside the limit of the method and outside that of the variant.
        wide = self.box_with({(row, column): -25.0, (row + 3, column): 25.0})
        reading = self.corridor.read(wide)
        self.assertTrue(1400.0 < reading.place().apart_m < 1850.0)
        self.assertEqual((reading.place().difference, reading.place(pair_limit=1400.0).difference), (50.0, 25.0))
        judged = self.corridor.judge(wide)
        self.assertEqual((judged.result, judged.placement.difference), (rc.IN_DOUBT, 50.0))
        self.assertEqual([(variant.name, variant.below_floor) for variant in judged.variants],
                         [("diagonals_joined", False), ("no_mending", False), ("pair_limit", True)])
        self.assertEqual((judged.variants[0].away_m, judged.variants[1].away_m), (0.0, 0.0))
        # Four radials on they are past the limit of the method too.
        self.assertGreater(math.dist(self.places[row, column], self.places[row + 4, column]), 1850.0)
        judged = self.corridor.judge(self.box_with({(row, column): -25.0, (row + 4, column): 25.0}))
        self.assertEqual((judged.result, judged.placement.difference), (rc.NOT_PLACED, 25.0))

    def test_a_variant_more_than_1000_m_away_puts_the_sweep_in_doubt(self):
        (row, column) = self.gate()
        # The pair of the method is 50 m per second across three radials, too far apart for the limit of 1,400 m.
        # One gate out, the variant takes a pair of 45 that shares a gate with it. Five gates out that pair is too
        # far apart as well, and the variant takes the pair of 40 across two radials.
        for gates_out, difference, second, result in ((1, 45.0, (row + 3, column), rc.PLACED),
                                                      (5, 40.0, (row + 3, column + 5), rc.IN_DOUBT)):
            with self.subTest(gates_out=gates_out):
                first = (row + 1, column + gates_out)
                values = {(row, column): -25.0, (row + 3, column): 25.0, first: -20.0, (row + 3, column + gates_out): 20.0}
                judged = self.corridor.judge(self.box_with(values))
                self.assertEqual((judged.result, judged.placement.difference), (result, 50.0))
                limited = judged.variants[2]
                self.assertEqual((limited.name, limited.placement.difference, limited.below_floor), ("pair_limit", difference, False))
                (ax, ay), (bx, by) = self.places[row, column], self.places[row + 3, column]
                (cx, cy), (dx, dy) = self.places[first], self.places[second]
                on_the_plane = math.dist(((ax + bx) / 2, (ay + by) / 2), ((cx + dx) / 2, (cy + dy) / 2))
                self.assertAlmostEqual(limited.away_m, on_the_plane, delta=on_the_plane * 0.005)
                # The distance is taken on the ellipsoid, between the two centers as the record gives them.
                own, other = judged.placement, limited.placement
                self.assertEqual(limited.away_m, rc.geodesic(own.latitude, own.longitude, other.latitude, other.longitude)[0])
                self.assertNotEqual(limited.away_m, on_the_plane)
                self.assertEqual(on_the_plane > 1100.0, result == rc.IN_DOUBT)
                self.assertEqual(on_the_plane < 400.0, result == rc.PLACED)
                self.assertEqual([variant.away_m for variant in judged.variants[:2]], [0.0, 0.0])


@unittest.skipUnless(os.environ.get("ATLAS_LEVEL2_VOLUMES"), "ATLAS_LEVEL2_VOLUMES names no directory with the 20 KTLX volumes of the note")
class ArchivedVolumesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.directory = Path(os.environ["ATLAS_LEVEL2_VOLUMES"])
        package = Placement(ROOT)
        cls.corridor = rc.Corridor(RADAR, package.plane, package.ring)
        cls.sha256 = dict(VOLUME_ROW.findall(NOTE.read_text(encoding="utf-8")))

    def judged(self, name):
        path = self.directory / f"KTLX{name}.gz"
        # Each of the 20 volumes is the file the note lists, by its SHA-256. The note gives none for the two beside them.
        if name in self.sha256:
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), self.sha256[name])
        volume = level2.read_volume_file(path)
        sweep = rc.order(rc.lowest_doppler_sweep(volume), self.corridor.pivot)
        box = self.corridor.box(sweep)
        return sweep, box, self.corridor.judge(box)

    def test_every_pair_of_the_first_table_of_the_note_is_computed_again(self):
        self.assertTrue(self.directory.is_dir(), "ATLAS_LEVEL2_VOLUMES does not name a directory")
        rows = PAIR_ROW.findall(NOTE.read_text(encoding="utf-8"))
        self.assertEqual(len(rows), 20)
        self.assertEqual(sorted(self.sha256), sorted(row[0] for row in rows))
        words = {rc.PLACED: "placed", rc.IN_DOUBT: "in doubt", rc.NOT_PLACED: "not placed"}
        valid, moved, left, left_out, turns, apart, seams, neighbors, unfolded = [], [], [], set(), [], [], {}, {}, 0
        for row in rows:
            with self.subTest(volume=row[0]):
                sweep, box, judged = self.judged(row[0])
                own = judged.placement
                farthest = ""
                if judged.variants:
                    farthest = f"{max(variant.away_m for variant in judged.variants):,.0f}"
                    if any(variant.below_floor for variant in judged.variants):
                        farthest += ", and below the floor"
                second = (own.time + datetime.timedelta(milliseconds=500)).strftime("%H:%M:%S")
                self.assertEqual((second, f"{own.azimuth:.1f}", f"{own.range_m / 1000:.2f}", f"{own.height_m:,.0f}",
                                  f"{own.beam_height_m:,.0f}", f"{own.beam_width_m:,.0f}", f"{own.apart_m:,.0f}",
                                  f"{own.difference:.1f}", farthest, words[judged.result]), row[1:])
                valid.append(sum(byte > 1 for run in box.stored for byte in run))
                moved.append(own.gates_moved)
                left.append(own.breaks_left)
                left_out.add(sweep.left_out)
                turns.append((sweep.end - sweep.start).total_seconds())
                if judged.result != rc.NOT_PLACED:
                    apart.append(abs((own.second.time - own.first.time).total_seconds()))
                if judged.result == rc.PLACED:
                    if any(after < before for before, after in zip(box.times, box.times[1:])):
                        seams[second] = f"{box.seam_azimuth:.1f}"
                    unfolded += own.first.stored != own.first.unfolded or own.second.stored != own.second.unfolded
                    radials = box.azimuths.index(own.second.azimuth) - box.azimuths.index(own.first.azimuth)
                    if radials == 1 and abs(own.second.slant_m - own.first.slant_m) <= box.gate_m:
                        neighbors[second] = (own.first.stored, own.second.stored, own.first.unfolded, own.second.unfolded)
        # The counts the note gives beside its tables, in the order it gives them.
        self.assertEqual(left_out, {2, 3})
        self.assertEqual((min(turns), max(turns)), (18.64, 18.685))
        self.assertEqual(len(neighbors), 6)
        # On five of the six the unfolding reads the two gates two whole intervals further apart than they are stored.
        further = [round(abs(second - first), 1) for first, second, low, high in neighbors.values()
                   if round(((high - low) - (second - first)) / 52.2, 6) == 2]
        self.assertEqual((len(further), min(further), max(further)), (5, 11.5, 25.5))
        self.assertEqual(neighbors["00:37:35"], (7.5, -4.0, -44.7, 48.2))
        self.assertEqual((min(moved), max(moved)), (0, 12))
        self.assertEqual((min(left), max(left)), (7, 89))
        self.assertEqual(seams, {"23:37:08": "279.9", "00:17:58": "304.5", "00:42:29": "292.8"})
        self.assertEqual((len(apart), 0.15 < max(apart) < 0.16), (17, True))
        self.assertEqual(unfolded, 11)
        self.assertEqual((min(valid), max(valid), round(sum(valid), -4)), (17_686, 19_982, 380_000))

    def test_the_two_volumes_beside_the_20_end_as_the_note_says(self):
        for name in ("19990503_225552", "19990504_005702"):
            if not (self.directory / f"KTLX{name}.gz").is_file():
                self.skipTest(f"KTLX{name}.gz is not in the directory")
        _, _, early = self.judged("19990503_225552")
        self.assertEqual((early.result, early.placement.difference), (rc.IN_DOUBT, 45.7))
        self.assertEqual([variant.below_floor for variant in early.variants], [False, True, True])
        _, _, late = self.judged("19990504_005702")
        self.assertEqual((late.result, late.placement.difference, late.variants), (rc.NOT_PLACED, 35.0, ()))


if __name__ == "__main__":
    unittest.main()
