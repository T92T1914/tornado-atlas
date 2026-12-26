"""Place a velocity couplet on the lowest Doppler sweep of a radar volume, in the standard library.

The rules are steps 2 to 13 of `docs/bridge-creek-moore-radar-track.md`. The
radials of a sweep are put in order, each gate is placed on the ground, the
stored velocities near a published damage outline are unfolded, and the two
gates less than a stated distance apart whose velocities differ most give a
center halfway between them. The sweep is then placed three more times with
one rule changed each time, and a sweep whose center depends on the rule is
left in doubt.

A center is the place of a velocity signature in one sweep of one radar, at
the height of the beam there. It is not a position of a tornado, and nothing
here gives a width or a wind.

Velocities are held in whole hundredths of a meter per second. Two equal
differences then compare as equal, and every rule of the note for a tie
applies as written.

A gate is placed on the WGS84 ellipsoid by the direct and inverse formulas
of Vincenty (1975), "Direct and inverse solutions of geodesics on the
ellipsoid with application of nested equations", Survey Review 23 (176),
pages 88 to 93, DOI 10.1179/sre.1975.23.176.88. The tests check both against
straight lines through the Earth and against the arc of a meridian.
"""
from __future__ import annotations

import bisect
import collections
import datetime
import math
from typing import NamedTuple

from . import level2
from .outline_midline import WGS84_A, inside, point_to_line

WGS84_F = 1 / 298.257223563
WGS84_B = WGS84_A * (1 - WGS84_F)
# How far beyond the nearest and the farthest place of the outline a gate is still placed before the
# corridor is asked. It only saves work. The margin of the method is added to it.
REACH_SLACK_M = 2000.0
PLACED, IN_DOUBT, NOT_PLACED = "placed", "in_doubt", "not_placed"


class Method(NamedTuple):
    """The numbers of the method, each as the note gives it."""

    earth_radius_m: float = 6_371_000.0
    earth_factor: float = 4.0 / 3.0
    turn_left_out_degrees: float = 0.5
    margin_m: float = 3000.0
    box_radials: int = 3
    box_gates: int = 12
    pair_limit_m: float = 1850.0
    floor_ms: float = 40.0
    doubt_m: float = 1000.0
    doubt_pair_limit_m: float = 1400.0
    beam_degrees: float = 0.95
    effective_beam_degrees: float = 1.25
    mending_passes: int = 200


class Radar(NamedTuple):
    """Where a radar stands, in degrees."""

    latitude: float
    longitude: float


class Sweep(NamedTuple):
    """The radials of one sweep that the method keeps, in order of azimuth from a pivot."""

    radials: tuple
    seam_azimuth: float
    left_out: int
    mean_elevation: float
    start: datetime.datetime
    end: datetime.datetime


class Box(NamedTuple):
    """The radials and gates of a sweep around the corridor, with what places them.

    `stored` holds the velocity bytes of the gates of the box, one run for
    each radial. `first_radial` and `first_gate` say where the box begins in
    the ordered sweep. `first_gate_m` is the slant range of the center of the
    first gate of the sweep, as the file gives it.
    """

    azimuths: tuple
    elevations: tuple
    times: tuple
    stored: tuple
    first_radial: int
    first_gate: int
    first_gate_m: int
    gate_m: int
    nyquist: float
    resolution: int
    mean_elevation: float
    seam_azimuth: float
    start: datetime.datetime
    end: datetime.datetime


class Gate(NamedTuple):
    """One gate of a pair. Both velocities are in meters per second."""

    azimuth: float
    slant_m: float
    time: datetime.datetime
    stored: float
    unfolded: float


class Placement(NamedTuple):
    """The pair of one sweep under one form of the rules, and the center halfway between its gates.

    `first` is the gate at the lower azimuth. The heights are above the
    antenna. `difference` is a property of the pair under these rules and not
    a wind.
    """

    first: Gate
    second: Gate
    apart_m: float
    difference: float
    longitude: float
    latitude: float
    time: datetime.datetime
    range_m: float
    azimuth: float
    height_m: float
    beam_height_m: float
    beam_width_m: float
    gates_moved: int
    passes: int
    breaks_left: int


class Variant(NamedTuple):
    """One of the three placements with a rule changed, and how far its center lies from the center of the method."""

    name: str
    placement: Placement | None
    away_m: float | None
    below_floor: bool


class Judgement(NamedTuple):
    """How one sweep ends: placed, in doubt or not placed, with the pair of the method and its three variants.

    A sweep that is not placed has no variants, and one with no pair has no placement.
    """

    result: str
    placement: Placement | None
    variants: tuple


class SeamError(ValueError):
    """The two gates of a pair lie on the two sides of the seam of their sweep."""


def _vincenty_terms(cos2_alpha):
    u2 = cos2_alpha * (WGS84_A * WGS84_A - WGS84_B * WGS84_B) / (WGS84_B * WGS84_B)
    a = 1 + u2 / 16384 * (4096 + u2 * (-768 + u2 * (320 - 175 * u2)))
    b = u2 / 1024 * (256 + u2 * (-128 + u2 * (74 - 47 * u2)))
    return a, b


def _vincenty_delta(b, sin_sigma, cos_sigma, cos_2m):
    return b * sin_sigma * (cos_2m + b / 4 * (cos_sigma * (-1 + 2 * cos_2m * cos_2m)
                                             - b / 6 * cos_2m * (-3 + 4 * sin_sigma * sin_sigma) * (-3 + 4 * cos_2m * cos_2m)))


class Ray:
    """The geodesic that leaves a point of the WGS84 ellipsoid at an azimuth."""

    def __init__(self, latitude, longitude, azimuth):
        alpha = math.radians(azimuth)
        self.sin_a, self.cos_a = math.sin(alpha), math.cos(alpha)
        tan_u = (1 - WGS84_F) * math.tan(math.radians(latitude))
        self.cos_u = 1 / math.sqrt(1 + tan_u * tan_u)
        self.sin_u = tan_u * self.cos_u
        self.sigma_1 = math.atan2(tan_u, self.cos_a)
        self.sin_alpha = self.cos_u * self.sin_a
        self.cos2_alpha = 1 - self.sin_alpha * self.sin_alpha
        self.a, self.b = _vincenty_terms(self.cos2_alpha)
        self.longitude = longitude

    def at(self, distance):
        """The latitude and longitude of the point at a distance in meters along the geodesic."""
        first = distance / (WGS84_B * self.a)
        sigma = first
        for _ in range(100):
            cos_2m = math.cos(2 * self.sigma_1 + sigma)
            sin_sigma, cos_sigma = math.sin(sigma), math.cos(sigma)
            new = first + _vincenty_delta(self.b, sin_sigma, cos_sigma, cos_2m)
            done = abs(new - sigma) < 1e-13
            sigma = new
            if done:
                break
        else:
            raise ValueError("The direct geodesic did not settle")
        cos_2m = math.cos(2 * self.sigma_1 + sigma)
        sin_sigma, cos_sigma = math.sin(sigma), math.cos(sigma)
        across = self.sin_u * sin_sigma - self.cos_u * cos_sigma * self.cos_a
        latitude = math.atan2(self.sin_u * cos_sigma + self.cos_u * sin_sigma * self.cos_a,
                              (1 - WGS84_F) * math.hypot(self.sin_alpha, across))
        turn = math.atan2(sin_sigma * self.sin_a, self.cos_u * cos_sigma - self.sin_u * sin_sigma * self.cos_a)
        c = WGS84_F / 16 * self.cos2_alpha * (4 + WGS84_F * (4 - 3 * self.cos2_alpha))
        turn -= (1 - c) * WGS84_F * self.sin_alpha * (
            sigma + c * sin_sigma * (cos_2m + c * cos_sigma * (-1 + 2 * cos_2m * cos_2m)))
        return math.degrees(latitude), self.longitude + math.degrees(turn)


def destination(latitude, longitude, azimuth, distance):
    """The latitude and longitude at a distance in meters from a point, along the geodesic that leaves it at an azimuth."""
    return Ray(latitude, longitude, azimuth).at(distance)


def geodesic(latitude_1, longitude_1, latitude_2, longitude_2):
    """The length in meters of the geodesic between two points of the WGS84 ellipsoid, and its azimuth at the first.

    Two points that coincide give a length of zero and an azimuth of zero.
    Where two points lie nearly opposite each other and the inverse formula
    does not settle, they are refused.
    """
    wide = math.radians(longitude_2 - longitude_1)
    u_1 = math.atan((1 - WGS84_F) * math.tan(math.radians(latitude_1)))
    u_2 = math.atan((1 - WGS84_F) * math.tan(math.radians(latitude_2)))
    sin_1, cos_1, sin_2, cos_2 = math.sin(u_1), math.cos(u_1), math.sin(u_2), math.cos(u_2)
    turn = wide
    for _ in range(200):
        sin_turn, cos_turn = math.sin(turn), math.cos(turn)
        east, north = cos_2 * sin_turn, cos_1 * sin_2 - sin_1 * cos_2 * cos_turn
        sin_sigma = math.hypot(east, north)
        if sin_sigma == 0:
            return 0.0, 0.0
        cos_sigma = sin_1 * sin_2 + cos_1 * cos_2 * cos_turn
        sigma = math.atan2(sin_sigma, cos_sigma)
        sin_alpha = cos_1 * cos_2 * sin_turn / sin_sigma
        cos2_alpha = 1 - sin_alpha * sin_alpha
        cos_2m = cos_sigma - 2 * sin_1 * sin_2 / cos2_alpha if cos2_alpha else 0.0
        c = WGS84_F / 16 * cos2_alpha * (4 + WGS84_F * (4 - 3 * cos2_alpha))
        new = wide + (1 - c) * WGS84_F * sin_alpha * (
            sigma + c * sin_sigma * (cos_2m + c * cos_sigma * (-1 + 2 * cos_2m * cos_2m)))
        done = abs(new - turn) < 1e-13
        turn = new
        if done:
            break
    else:
        raise ValueError("The inverse geodesic did not settle")
    a, b = _vincenty_terms(cos2_alpha)
    length = WGS84_B * a * (sigma - _vincenty_delta(b, sin_sigma, cos_sigma, cos_2m))
    return length, math.degrees(math.atan2(east, north)) % 360.0


def beam(slant_m, elevation, method=Method()):
    """The height of the beam center above the antenna and the distance over the ground, both in meters.

    The model is an Earth of four thirds its radius. The elevation is in
    degrees.
    """
    radius = method.earth_factor * method.earth_radius_m
    angle = math.radians(elevation)
    height = math.sqrt(slant_m * slant_m + radius * radius + 2.0 * slant_m * radius * math.sin(angle)) - radius
    return height, radius * math.asin(slant_m * math.cos(angle) / (radius + height))


def lowest_doppler_sweep(volume):
    """The radials of the sweep with the lowest number among those of a volume that hold velocity, in the order recorded."""
    by_number = level2.sweeps(volume)
    numbers = [number for number in sorted(by_number) if any(radial.velocity for radial in by_number[number])]
    if not numbers:
        raise ValueError("The volume holds no sweep with velocity")
    return by_number[numbers[0]]


def order(radials, pivot, method=Method()):
    """Step 2 of the method: the radials of one sweep in order of azimuth, counted from the pivot.

    The radials come in the order recorded. Those recorded after the antenna
    is back within the stated angle of its first azimuth are left out. Two
    radials next to each other in the order are neighbors whatever the angle
    between them, so a sweep with radials missing is read as if it had none
    missing.
    """
    if not radials:
        raise ValueError("The sweep holds no radial")
    first = radials[0]
    same = (first.nyquist_velocity, first.velocity_resolution, first.doppler_first_gate_m, first.doppler_gate_m, len(first.velocity))
    for radial in radials:
        if (radial.nyquist_velocity, radial.velocity_resolution, radial.doppler_first_gate_m, radial.doppler_gate_m,
                len(radial.velocity)) != same:
            raise ValueError("The radials of the sweep differ in their gates or in their Nyquist velocity")
    if first.velocity_resolution not in level2.VELOCITY_STEPS or not first.velocity:
        raise ValueError("The sweep holds no velocity the method can read")
    turned, kept = 0.0, [first]
    for before, after in zip(radials, radials[1:]):
        step = (after.azimuth - before.azimuth) % 360.0
        if step >= 180.0:
            raise ValueError("The antenna does not turn toward greater azimuth through the sweep")
        turned += step
        if turned < 360.0 - method.turn_left_out_degrees:
            kept.append(after)
    ordered = sorted(kept, key=lambda radial: (radial.azimuth - pivot) % 360.0)
    return Sweep(radials=tuple(ordered), seam_azimuth=first.azimuth, left_out=len(radials) - len(kept),
                 mean_elevation=math.fsum(radial.elevation for radial in kept) / len(kept),
                 start=min(radial.time for radial in kept), end=max(radial.time for radial in kept))


def whole_intervals(difference, interval):
    """The count of whole intervals nearest a difference. Halfway between two counts, the even one."""
    count, rest = divmod(2 * difference + interval, 2 * interval)
    return count - 1 if rest == 0 and count % 2 else count


def unfold(values, columns, interval, diagonals=False):
    """Step 6 of the method, the tree: the whole intervals each gate moves by, and the group of each gate.

    `values` holds the stored velocity of every gate of the box, radial after
    radial, and None where a gate has none. Each gate of a group carries the
    place of one gate of that group as the name of the group.
    """
    size = len(values)
    rows = size // columns
    edges = []
    for place, value in enumerate(values):
        if value is None:
            continue
        row, column = divmod(place, columns)
        others = []
        if column + 1 < columns:
            others.append(place + 1)
        if row + 1 < rows:
            others.append(place + columns)
            if diagonals:
                if column + 1 < columns:
                    others.append(place + columns + 1)
                if column:
                    others.append(place + columns - 1)
        for other in others:
            if values[other] is not None:
                difference = value - values[other]
                edges.append((abs(difference - interval * ((2 * difference + interval) // (2 * interval))), place, other))
    edges.sort()
    counts = [0] * size
    group = list(range(size))
    members = {}
    for _, first, second in edges:
        stays, moves = group[first], group[second]
        if stays == moves:
            continue
        staying, moving = members.setdefault(stays, [first]), members.setdefault(moves, [second])
        shift = whole_intervals((values[first] + counts[first] * interval) - (values[second] + counts[second] * interval), interval)
        if len(moving) > len(staying):
            staying, moving, stays, moves, shift = moving, staying, moves, stays, -shift
        for place in moving:
            counts[place] += shift
            group[place] = stays
        staying.extend(moving)
        del members[moves]
    for places in members.values():
        tally = collections.Counter(counts[place] for place in places)
        most = max(tally.values())
        common = min(count for count, gates in tally.items() if gates == most)
        for place in places:
            counts[place] -= common
    return counts, group


def breaks_at(field, columns, place, value, nyquist):
    """How many of the eight neighbors of a gate lie further from a value than the Nyquist velocity."""
    rows = len(field) // columns
    row, column = divmod(place, columns)
    found = 0
    for other_row in (row - 1, row, row + 1):
        if 0 <= other_row < rows:
            for other_column in (column - 1, column, column + 1):
                if 0 <= other_column < columns and (other_row != row or other_column != column):
                    other = field[other_row * columns + other_column]
                    if other is not None and abs(other - value) > nyquist:
                        found += 1
    return found


def breaks(field, columns, nyquist):
    """The count of pairs of neighboring gates, diagonals included, that differ by more than the Nyquist velocity."""
    return sum(breaks_at(field, columns, place, value, nyquist) for place, value in enumerate(field) if value is not None) // 2


def mend(field, columns, nyquist, interval, passes):
    """Step 7 of the method: the mended field, the count of gates moved and the count of passes."""
    field = list(field)
    moved, done = 0, 0
    while True:
        broken = [place for place, value in enumerate(field) if value is not None and breaks_at(field, columns, place, value, nyquist)]
        moves = 0
        for place in broken:
            value = field[place]
            here = breaks_at(field, columns, place, value, nyquist)
            if not here:
                continue
            down = breaks_at(field, columns, place, value - interval, nyquist)
            up = breaks_at(field, columns, place, value + interval, nyquist)
            if min(down, up) < here:
                field[place] = value - interval if down <= up else value + interval
                moves += 1
        done += 1
        moved += moves
        if not moves or done >= passes:
            return field, moved, done


class Corridor:
    """A published damage outline, widened by the margin of the method, as one radar reads it.

    The ring is one closed ring of longitudes and latitudes as published. The
    plane is the local plane the package of the event uses.
    """

    def __init__(self, radar, plane, ring, method=Method()):
        if len(ring) < 4 or list(ring[0]) != list(ring[-1]):
            raise ValueError("A corridor needs one closed ring")
        self.radar, self.plane, self.method = radar, plane, method
        self.ring = plane.line(ring)
        seen = [geodesic(radar.latitude, radar.longitude, latitude, longitude) for longitude, latitude in ring[:-1]]
        east = math.fsum(math.sin(math.radians(bearing)) for _, bearing in seen)
        north = math.fsum(math.cos(math.radians(bearing)) for _, bearing in seen)
        # Azimuths are counted from the direction opposite the mean bearing of the outline, so north never splits the corridor.
        self.pivot = (math.degrees(math.atan2(east, north)) + 180.0) % 360.0
        # No gate nearer the radar than the outline less this reach, or further than its farthest vertex and
        # this reach, can lie in the corridor. The nearest place of the outline is measured on the plane.
        reach = method.margin_m + REACH_SLACK_M
        here = plane.to_xy(radar.longitude, radar.latitude)
        self.nearest = (0.0 if inside(self.ring, *here) else point_to_line(here, self.ring)) - reach
        self.farthest = max(length for length, _ in seen) + reach
        # The segments of the ring by the squares of the plane they pass, each square as wide as the margin,
        # and by the rows of those squares, for the count of crossings.
        self.squares, self.bands = {}, {}
        for index, ((ax, ay), (bx, by)) in enumerate(zip(self.ring, self.ring[1:])):
            low, high = self._square(min(ax, bx), min(ay, by)), self._square(max(ax, bx), max(ay, by))
            for band in range(low[1], high[1] + 1):
                self.bands.setdefault(band, []).append(index)
                for column in range(low[0], high[0] + 1):
                    self.squares.setdefault((column, band), []).append(index)

    def _square(self, x, y):
        return math.floor(x / self.method.margin_m), math.floor(y / self.method.margin_m)

    def holds(self, x, y):
        """Step 5 of the method: whether a place of the plane is inside the outline or within the margin of it."""
        column, band = self._square(x, y)
        ring = self.ring
        crossings = False
        for index in self.bands.get(band, ()):
            (ax, ay), (bx, by) = ring[index], ring[index + 1]
            if (ay > y) != (by > y) and x < ax + (bx - ax) * (y - ay) / (by - ay):
                crossings = not crossings
        if crossings:
            return True
        limit = self.method.margin_m * self.method.margin_m
        tried = set()
        for near_column in (column - 1, column, column + 1):
            for near_band in (band - 1, band, band + 1):
                for index in self.squares.get((near_column, near_band), ()):
                    if index in tried:
                        continue
                    tried.add(index)
                    (ax, ay), (bx, by) = ring[index], ring[index + 1]
                    dx, dy = bx - ax, by - ay
                    square = dx * dx + dy * dy
                    t = 0.0 if square == 0 else max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / square))
                    if (x - ax - t * dx) ** 2 + (y - ay - t * dy) ** 2 <= limit:
                        return True
        return False

    def ground(self, slant_m, mean_elevation):
        """The distance over the ground of a gate, or None for a gate the corridor cannot hold."""
        if slant_m <= 0:
            return None
        distance = beam(slant_m, mean_elevation, self.method)[1]
        return distance if self.nearest <= distance <= self.farthest else None

    def candidates(self, azimuths, grounds):
        """Steps 3 and 5 of the method: the places on the local plane of the gates the corridor holds, by radial and gate.

        `grounds` gives the distance over the ground of each gate of a radial, as `ground` does.
        Every gate the corridor does not hold is absent.
        """
        distances = [(gate, distance) for gate, distance in enumerate(grounds) if distance is not None]
        found = {}
        for radial, azimuth in enumerate(azimuths):
            ray = Ray(self.radar.latitude, self.radar.longitude, azimuth)
            for gate, distance in distances:
                latitude, longitude = ray.at(distance)
                x, y = self.plane.to_xy(longitude, latitude)
                if self.holds(x, y):
                    found[radial, gate] = (x, y)
        return found

    def box(self, sweep):
        """The box of a sweep: the radials and gates of the corridor and a stated count more on every side."""
        method, radials = self.method, sweep.radials
        first = radials[0]
        gates = len(first.velocity)
        grounds = [self.ground(first.doppler_first_gate_m + first.doppler_gate_m * gate, sweep.mean_elevation) for gate in range(gates)]
        found = self.candidates([radial.azimuth for radial in radials], grounds)
        if not found:
            raise ValueError("No gate of the sweep lies in the corridor")
        rows, columns = [radial for radial, _ in found], [gate for _, gate in found]
        if max(rows) - min(rows) >= len(radials) // 2:
            raise ValueError("The corridor reaches across the pivot of the sweep")
        low_row, high_row = max(0, min(rows) - method.box_radials), min(len(radials), max(rows) + method.box_radials + 1)
        low_gate, high_gate = max(0, min(columns) - method.box_gates), min(gates, max(columns) + method.box_gates + 1)
        kept = radials[low_row:high_row]
        return Box(azimuths=tuple(radial.azimuth for radial in kept), elevations=tuple(radial.elevation for radial in kept),
                   times=tuple(radial.time for radial in kept), stored=tuple(radial.velocity[low_gate:high_gate] for radial in kept),
                   first_radial=low_row, first_gate=low_gate, first_gate_m=first.doppler_first_gate_m, gate_m=first.doppler_gate_m,
                   nyquist=first.nyquist_velocity, resolution=first.velocity_resolution, mean_elevation=sweep.mean_elevation,
                   seam_azimuth=sweep.seam_azimuth, start=sweep.start, end=sweep.end)

    def read(self, box):
        """The box as the placements read it: every gate with its place, its stored velocity and whether the corridor holds it."""
        return Reading(self, box)

    def place(self, box, diagonals=False, mending=True, pair_limit=None):
        """Steps 6 to 11 of the method on one box, or the same with one rule changed. None where no two gates form a pair."""
        return self.read(box).place(diagonals, mending, pair_limit)

    def judge(self, box):
        """Steps 6 to 13 of the method: the placement of a box, its three variants and the result."""
        reading, method = self.read(box), self.method
        own = reading.place()
        if own is None or reading.below_floor(own):
            return Judgement(NOT_PLACED, own, ())
        variants = []
        for name, rule in (("diagonals_joined", {"diagonals": True}), ("no_mending", {"mending": False}),
                           ("pair_limit", {"pair_limit": method.doubt_pair_limit_m})):
            other = reading.place(**rule)
            away = None if other is None else geodesic(own.latitude, own.longitude, other.latitude, other.longitude)[0]
            variants.append(Variant(name, other, away, other is None or reading.below_floor(other)))
        doubt = any(variant.below_floor or variant.away_m > method.doubt_m for variant in variants)
        return Judgement(IN_DOUBT if doubt else PLACED, own, tuple(variants))


class Reading:
    """One box with the place of each gate, read by a corridor."""

    def __init__(self, corridor, box):
        if box.resolution not in level2.VELOCITY_STEPS:
            raise ValueError(f"Unknown velocity resolution code {box.resolution}")
        if len({len(run) for run in box.stored}) != 1 or len(box.stored) != len(box.azimuths):
            raise ValueError("The radials of the box differ in their gates")
        self.corridor, self.box = corridor, box
        self.columns = len(box.stored[0])
        step = round(level2.VELOCITY_STEPS[box.resolution] * 100)
        self.nyquist = round(box.nyquist * 100)
        self.interval = 2 * self.nyquist
        self.values = [(byte - 129) * step if byte > level2.RANGE_FOLDED else None for run in box.stored for byte in run]
        self.slants = [box.first_gate_m + box.gate_m * (box.first_gate + gate) for gate in range(self.columns)]
        self.grounds = [corridor.ground(slant, box.mean_elevation) for slant in self.slants]
        self.places = corridor.candidates(box.azimuths, self.grounds)
        self.fields = {}

    def below_floor(self, placement):
        """Step 12 of the method: whether the difference of a pair is below the floor."""
        return round(placement.difference * 100) < round(self.corridor.method.floor_ms * 100)

    def field(self, diagonals, mending):
        """The unfolded velocity of every gate, the group of every gate and what the mending did."""
        if (diagonals, mending) not in self.fields:
            if (diagonals, False) not in self.fields:
                counts, group = unfold(self.values, self.columns, self.interval, diagonals)
                joined = [None if value is None else value + count * self.interval for value, count in zip(self.values, counts)]
                self.fields[diagonals, False] = (joined, group, 0, 0)
            if mending:
                joined, group, _, _ = self.fields[diagonals, False]
                mended, moved, passes = mend(joined, self.columns, self.nyquist, self.interval, self.corridor.method.mending_passes)
                self.fields[diagonals, True] = (mended, group, moved, passes)
        return self.fields[diagonals, mending]

    def pair(self, field, group, limit):
        """Step 8 of the method: the two gates of the pair, the lower azimuth first, and their distance.

        None where no gate has a greater velocity than a gate of its group at a lower azimuth and less than the limit away.
        """
        box, columns, places = self.box, self.columns, self.places
        by_radial = {}
        for (radial, gate) in sorted(places):
            if field[radial * columns + gate] is not None:
                by_radial.setdefault(radial, []).append(gate)
        highest = {radial: max(field[radial * columns + gate] for gate in gates) for radial, gates in by_radial.items()}
        radials = sorted(by_radial)
        # The two bounds below only save work. A pair closer than the limit is never further apart in range
        # than this count of gates, taken at the least distance over the ground between two gates next to
        # each other, and a gate is never closer to a radial than its distance from the radar times the sine
        # of the angle between that radial and its own. Both leave two percent to spare, ten times what the
        # plane differs from the ground by.
        loose = limit * 1.02
        reached = [distance for distance in self.grounds if distance is not None]
        window = int(loose / min((far - near for near, far in zip(reached, reached[1:])), default=box.gate_m)) + 1
        apart_sine = {}
        for index, radial in enumerate(radials):
            for other_radial in radials[index + 1:]:
                turn = (box.azimuths[other_radial] - box.azimuths[radial] + 180.0) % 360.0 - 180.0
                if turn > 0:
                    apart_sine[radial, other_radial] = math.sin(math.radians(turn)) if turn < 90.0 else 1.0
        best, found = 0, None
        for index, radial in enumerate(radials):
            later = [(other, apart_sine[radial, other]) for other in radials[index + 1:] if (radial, other) in apart_sine]
            for gate in by_radial[radial]:
                first = radial * columns + gate
                value, (x, y), distance = field[first], places[radial, gate], self.grounds[gate]
                for other_radial, sine in later:
                    if distance * sine > loose or highest[other_radial] - value < best:
                        continue
                    gates = by_radial[other_radial]
                    for other_gate in gates[bisect.bisect_left(gates, gate - window):bisect.bisect_right(gates, gate + window)]:
                        second = other_radial * columns + other_gate
                        difference = field[second] - value
                        if difference > best and group[second] == group[first]:
                            other_x, other_y = places[other_radial, other_gate]
                            apart = math.hypot(other_x - x, other_y - y)
                            if apart < limit:
                                best, found = difference, (radial, gate, other_radial, other_gate, apart)
        return found

    def place(self, diagonals=False, mending=True, pair_limit=None):
        """Steps 6 to 11 of the method, or the same with one rule changed. None where no two gates form a pair."""
        corridor, box, columns = self.corridor, self.box, self.columns
        method = corridor.method
        field, group, moved, passes = self.field(diagonals, mending)
        found = self.pair(field, group, method.pair_limit_m if pair_limit is None else pair_limit)
        if found is None:
            return None
        radial, gate, other_radial, other_gate, apart = found
        if box.times[other_radial] < box.times[radial]:
            raise SeamError(f"The pair of the sweep that starts at {box.start.isoformat()} lies across its seam "
                            f"at {box.seam_azimuth:.2f} degrees")
        (ax, ay), (bx, by) = self.places[radial, gate], self.places[other_radial, other_gate]
        longitude, latitude = corridor.plane.to_ll((ax + bx) / 2.0, (ay + by) / 2.0)
        range_m, azimuth = geodesic(corridor.radar.latitude, corridor.radar.longitude, latitude, longitude)
        slant = (self.slants[gate] + self.slants[other_gate]) / 2.0
        elevation = (box.elevations[radial] + box.elevations[other_radial]) / 2.0
        gates = [Gate(azimuth=box.azimuths[row], slant_m=float(self.slants[column]), time=box.times[row],
                      stored=self.values[row * columns + column] / 100.0, unfolded=field[row * columns + column] / 100.0)
                 for row, column in ((radial, gate), (other_radial, other_gate))]
        return Placement(
            first=gates[0], second=gates[1], apart_m=apart,
            difference=(field[other_radial * columns + other_gate] - field[radial * columns + gate]) / 100.0,
            longitude=longitude, latitude=latitude,
            time=box.times[radial] + (box.times[other_radial] - box.times[radial]) / 2,
            range_m=range_m, azimuth=azimuth, height_m=beam(slant, elevation, method)[0],
            beam_height_m=slant * math.radians(method.beam_degrees),
            beam_width_m=slant * math.radians(method.effective_beam_degrees),
            gates_moved=moved, passes=passes, breaks_left=breaks(field, columns, self.nyquist))
