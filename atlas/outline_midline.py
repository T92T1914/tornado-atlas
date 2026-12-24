"""Plane geometry on a published damage outline, in the standard library.

The outline of a damage path is a polygon. Nothing in it says where the center
of the tornado was. This module computes a midline of the polygon by a stated
method and finds where other lines meet it. Every result is a computation of
the museum. None is a survey.
"""
from __future__ import annotations

import math

WGS84_A = 6378137.0
WGS84_E2 = 0.00669437999014


class Plane:
    """A local plane with its origin at a stated longitude and latitude.

    One degree east and one degree north each have a fixed length, taken from
    the WGS84 radii of curvature at the origin. The mapping is affine, so a
    straight segment of the plane is straight in longitude and latitude.
    """

    def __init__(self, longitude, latitude):
        sine = math.sin(math.radians(latitude))
        meridian = WGS84_A * (1 - WGS84_E2) / (1 - WGS84_E2 * sine * sine) ** 1.5
        normal = WGS84_A / math.sqrt(1 - WGS84_E2 * sine * sine)
        self.longitude, self.latitude = longitude, latitude
        self.east = math.radians(1) * normal * math.cos(math.radians(latitude))
        self.north = math.radians(1) * meridian

    def to_xy(self, longitude, latitude):
        return ((longitude - self.longitude) * self.east, (latitude - self.latitude) * self.north)

    def to_ll(self, x, y):
        return (self.longitude + x / self.east, self.latitude + y / self.north)

    def line(self, coordinates):
        return [self.to_xy(longitude, latitude) for longitude, latitude in coordinates]


def lengths(line):
    """The distance along a line at each of its vertices."""
    total = [0.0]
    for (ax, ay), (bx, by) in zip(line, line[1:]):
        total.append(total[-1] + math.hypot(bx - ax, by - ay))
    return total


def at(line, cumulative, distance):
    """The point of a line at a distance along it."""
    if distance <= 0:
        return line[0]
    if distance >= cumulative[-1]:
        return line[-1]
    low, high = 1, len(cumulative) - 1
    while low < high:
        middle = (low + high) // 2
        if cumulative[middle] >= distance:
            high = middle
        else:
            low = middle + 1
    fraction = (distance - cumulative[low - 1]) / (cumulative[low] - cumulative[low - 1])
    (ax, ay), (bx, by) = line[low - 1], line[low]
    return (ax + (bx - ax) * fraction, ay + (by - ay) * fraction)


def resample(line, count):
    cumulative = lengths(line)
    return [at(line, cumulative, cumulative[-1] * step / (count - 1)) for step in range(count)]


def smooth(points, half):
    """A moving average over the points on either side, cut short at the two ends."""
    out = []
    for index in range(len(points)):
        window = points[max(0, index - half):min(len(points), index + half + 1)]
        out.append((sum(p[0] for p in window) / len(window), sum(p[1] for p in window) / len(window)))
    return out


def inside(ring, x, y):
    hit = False
    for (ax, ay), (bx, by) in zip(ring, ring[1:]):
        if (ay > y) != (by > y) and x < ax + (bx - ax) * (y - ay) / (by - ay):
            hit = not hit
    return hit


def cuts_of(a, b, ring):
    """Where the segment from a to b meets a ring or a line, as fractions of the segment."""
    ax, ay = a
    dx, dy = b[0] - ax, b[1] - ay
    found = []
    for (px, py), (qx, qy) in zip(ring, ring[1:]):
        ex, ey = qx - px, qy - py
        den = dx * ey - dy * ex
        if den == 0:
            continue
        t = ((px - ax) * ey - (py - ay) * ex) / den
        u = ((px - ax) * dy - (py - ay) * dx) / den
        if 0 <= t <= 1 and 0 <= u <= 1:
            found.append(t)
    return found


def split(line, ring, keep_inside):
    """The pieces of a line that lie inside a ring, or the pieces outside it."""
    pieces, current = [], None
    for a, b in zip(line, line[1:]):
        if a == b:
            continue
        cuts = sorted(set([0.0, 1.0] + cuts_of(a, b, ring)))
        for low, high in zip(cuts, cuts[1:]):
            start = a if low == 0 else (a[0] + (b[0] - a[0]) * low, a[1] + (b[1] - a[1]) * low)
            end = b if high == 1 else (a[0] + (b[0] - a[0]) * high, a[1] + (b[1] - a[1]) * high)
            if inside(ring, (start[0] + end[0]) / 2, (start[1] + end[1]) / 2) == keep_inside:
                if current is not None and current[-1] == start:
                    current.append(end)
                else:
                    current = [start, end]
                    pieces.append(current)
            else:
                current = None
    return pieces


def merge(pieces):
    """Join pieces that share an end where exactly two of them meet."""
    pieces = [list(piece) for piece in pieces]
    changed = True
    while changed:
        changed = False
        ends = {}
        for index, piece in enumerate(pieces):
            for end in (piece[0], piece[-1]):
                ends.setdefault(end, []).append(index)
        for node, users in ends.items():
            if len(users) == 2 and users[0] != users[1]:
                first, second = pieces[users[0]], pieces[users[1]]
                if first[-1] != node:
                    first.reverse()
                if second[0] != node:
                    second.reverse()
                pieces[users[0]] = first + second[1:]
                del pieces[users[1]]
                changed = True
                break
    return pieces


def union_boundary(rings):
    """The boundary of the union of rings, each taken as a filled polygon."""
    lines = []
    for index, ring in enumerate(rings):
        parts = [ring]
        for other_index, other in enumerate(rings):
            if other_index != index:
                parts = [piece for part in parts for piece in split(part, other, False)]
        lines.extend(parts)
    return lines


def near_line(point, line, limit):
    for (ax, ay), (bx, by) in zip(line, line[1:]):
        dx, dy = bx - ax, by - ay
        square = dx * dx + dy * dy
        t = 0.0 if square == 0 else max(0.0, min(1.0, ((point[0] - ax) * dx + (point[1] - ay) * dy) / square))
        if (point[0] - ax - t * dx) ** 2 + (point[1] - ay - t * dy) ** 2 <= limit * limit:
            return True
    return False


def shared_border(first, second, limit=2.0):
    """The parts of the first boundary whose vertices lie within the limit of the second.

    Two neighboring areas of one file share the vertices of the line between
    them. Each argument is a list of runs of a boundary.
    """
    lines = []
    for run in first:
        flags = [any(near_line(point, other, limit) for other in second) for point in run]
        current = None
        for index in range(len(run) - 1):
            if flags[index] and flags[index + 1]:
                if current is not None and current[-1] == run[index]:
                    current.append(run[index + 1])
                else:
                    current = [run[index], run[index + 1]]
                    lines.append(current)
            else:
                current = None
    return lines


def point_to_line(point, line):
    best = float("inf")
    for (ax, ay), (bx, by) in zip(line, line[1:]):
        dx, dy = bx - ax, by - ay
        square = dx * dx + dy * dy
        t = 0.0 if square == 0 else max(0.0, min(1.0, ((point[0] - ax) * dx + (point[1] - ay) * dy) / square))
        best = min(best, (point[0] - ax - t * dx) ** 2 + (point[1] - ay - t * dy) ** 2)
    return math.sqrt(best)


def line_to_lines(line, others):
    """The least distance from a line to any of the other lines. Zero where they cross."""
    best = float("inf")
    for other in others:
        for a, b in zip(line, line[1:]):
            if cuts_of(a, b, other):
                return 0.0
        best = min(best, min(point_to_line(point, other) for point in line), min(point_to_line(point, line) for point in other))
    return best


class Outline:
    """One closed ring of a published outline, in a plane."""

    def __init__(self, ring, reach):
        if len(ring) < 4 or ring[0] != ring[-1]:
            raise ValueError("An outline is one closed ring")
        self.ring, self.reach = ring, reach

    def chord(self, point, tangent):
        """The cut across the outline at right angles to a direction, through a point.

        The cut reaches a fixed length to either side. Where it meets the
        outline in more than one piece, the piece nearest the point is the
        chord. Returns the two ends, or None when the cut misses the outline.
        """
        nx, ny = -tangent[1], tangent[0]
        a = (point[0] - nx * self.reach, point[1] - ny * self.reach)
        b = (point[0] + nx * self.reach, point[1] + ny * self.reach)
        cuts = sorted([0.0, 1.0] + cuts_of(a, b, self.ring))
        dx, dy = b[0] - a[0], b[1] - a[1]
        pieces = []
        for low, high in zip(cuts, cuts[1:]):
            if high > low and inside(self.ring, a[0] + dx * (low + high) / 2, a[1] + dy * (low + high) / 2):
                if pieces and pieces[-1][1] == low:
                    pieces[-1][1] = high
                else:
                    pieces.append([low, high])
        if not pieces:
            return None
        low, high = min(pieces, key=lambda piece: 0.0 if piece[0] <= 0.5 <= piece[1]
                        else min(abs(piece[0] - 0.5), abs(piece[1] - 0.5)))
        return (a[0] + dx * low, a[1] + dy * low), (a[0] + dx * high, a[1] + dy * high)

    def tips(self):
        """The two vertices of the ring farthest apart, the western one first, and their distance."""
        points = self.ring[:-1]
        best, first, second = -1.0, 0, 0
        for a in range(len(points)):
            ax, ay = points[a]
            for b in range(a + 1, len(points)):
                square = (points[b][0] - ax) ** 2 + (points[b][1] - ay) ** 2
                if square > best:
                    best, first, second = square, a, b
        if points[first][0] > points[second][0]:
            first, second = second, first
        return first, second, math.sqrt(best)

    def midline(self, count, window, last_window, passes):
        """A line from one tip of the ring to the other that keeps to the middle of it.

        The tips split the ring into two sides. Each side is cut into `count`
        points at equal fractions of its length, and the first line joins the
        midpoints of the pairs. Each pass smooths the line over `window`
        points and moves every point to the middle of the chord through it. A
        point with no chord stays where it is. Then the ends are set on the
        tips, the line is smoothed once over `last_window` points and the ends
        are set on the tips again.
        """
        points = self.ring[:-1]
        size = len(points)
        first, second, _ = self.tips()
        side_a = [points[(first + step) % size] for step in range(((second - first) % size) + 1)]
        side_b = [points[(first - step) % size] for step in range(((first - second) % size) + 1)]
        line = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(resample(side_a, count), resample(side_b, count))]
        for _ in range(passes):
            smoothed = smooth(line, window // 2)
            moved = []
            for index in range(count):
                before, after = smoothed[max(0, index - 1)], smoothed[min(count - 1, index + 1)]
                tx, ty = after[0] - before[0], after[1] - before[1]
                norm = math.hypot(tx, ty)
                cut = self.chord(smoothed[index], (tx / norm, ty / norm))
                moved.append(smoothed[index] if cut is None else ((cut[0][0] + cut[1][0]) / 2, (cut[0][1] + cut[1][1]) / 2))
            line = moved
        line[0], line[-1] = points[first], points[second]
        core = smooth(line, last_window // 2)
        return [points[first]] + core[1:-1] + [points[second]]


class Midline:
    """A computed midline of an outline, with the distance along it at each vertex."""

    def __init__(self, outline, line):
        self.outline, self.line = outline, line
        self.cumulative = lengths(line)
        self.length = self.cumulative[-1]

    def at(self, distance):
        return at(self.line, self.cumulative, distance)

    def project(self, point):
        """The distance along the midline of its point nearest a point, and how far apart the two are."""
        best, along = float("inf"), 0.0
        for index in range(len(self.line) - 1):
            ax, ay = self.line[index]
            dx, dy = self.line[index + 1][0] - ax, self.line[index + 1][1] - ay
            t = ((point[0] - ax) * dx + (point[1] - ay) * dy) / (dx * dx + dy * dy)
            t = 0.0 if t < 0 else 1.0 if t > 1 else t
            square = (point[0] - ax - t * dx) ** 2 + (point[1] - ay - t * dy) ** 2
            if square < best:
                best, along = square, self.cumulative[index] + t * (self.cumulative[index + 1] - self.cumulative[index])
        return along, math.sqrt(best)

    def width_at(self, distance, span=150.0):
        """The chord of the outline at right angles to the midline, whose direction is taken over the span to either side."""
        a, b = self.at(max(0.0, distance - span)), self.at(min(self.length, distance + span))
        norm = math.hypot(b[0] - a[0], b[1] - a[1])
        cut = self.outline.chord(self.at(distance), ((b[0] - a[0]) / norm, (b[1] - a[1]) / norm))
        return 0.0 if cut is None else math.hypot(cut[1][0] - cut[0][0], cut[1][1] - cut[0][1])

    def widths(self, low, high, edge=50.0, step=10.0):
        """The chord at every step along the midline from the edge on, kept where it lies between two distances."""
        found, count = [], 0
        while edge + count * step < self.length - edge:
            distance = edge + count * step
            if low <= distance <= high:
                found.append(self.width_at(distance))
            count += 1
        return found

    def pieces(self, lines, samples=200):
        """Every piece of the lines inside the outline, in order along the midline.

        Each piece carries the distance along the midline of the point nearest
        its middle, the least and the greatest distance any sampled point of
        it reaches, its length and how far its middle lies from the midline.
        """
        found = []
        for piece in merge([part for line in lines for part in split(line, self.outline.ring, True)]):
            cumulative = lengths(piece)
            if cumulative[-1] <= 0:
                continue
            reached = [self.project(at(piece, cumulative, cumulative[-1] * step / samples))[0] for step in range(samples + 1)]
            along, off = self.project(at(piece, cumulative, cumulative[-1] / 2))
            found.append({"along_m": along, "range_m": [min(reached), max(reached)], "length_m": cumulative[-1],
                          "middle_from_midline_m": off, "line": piece})
        return sorted(found, key=lambda piece: piece["along_m"])

    def runs_inside(self, rings):
        """The runs of the midline inside the area the rings bound, as distances along it.

        A ring drawn inside another is a part the area leaves out, so a point
        is inside the area when an odd number of the rings hold it.
        """
        runs, current = [], None
        for index, (a, b) in enumerate(zip(self.line, self.line[1:])):
            span = self.cumulative[index + 1] - self.cumulative[index]
            cuts = sorted(set([0.0, 1.0] + [t for ring in rings for t in cuts_of(a, b, ring)]))
            for low, high in zip(cuts, cuts[1:]):
                middle = (a[0] + (b[0] - a[0]) * (low + high) / 2, a[1] + (b[1] - a[1]) * (low + high) / 2)
                if sum(inside(ring, *middle) for ring in rings) % 2:
                    start = self.cumulative[index] + low * span
                    if current is not None and abs(current[1] - start) < 1e-9:
                        current[1] = self.cumulative[index] + high * span
                    else:
                        current = [start, self.cumulative[index] + high * span]
                        runs.append(current)
                else:
                    current = None
        return runs

    def meeting(self, first, second):
        """The point where two sets of lines meet that lies nearest the midline.

        Where the two share a length, every point of it counts. Returns the
        point, the number of meeting points and the shared length, or None
        when the two never meet.
        """
        points, shared = [], []
        for a, b in ((a, b) for line in first for a, b in zip(line, line[1:]) if a != b):
            dx, dy = b[0] - a[0], b[1] - a[1]
            for c, d in ((c, d) for line in second for c, d in zip(line, line[1:]) if c != d):
                ex, ey = d[0] - c[0], d[1] - c[1]
                den = dx * ey - dy * ex
                if den != 0:
                    t = ((c[0] - a[0]) * ey - (c[1] - a[1]) * ex) / den
                    u = ((c[0] - a[0]) * dy - (c[1] - a[1]) * dx) / den
                    if 0 <= t <= 1 and 0 <= u <= 1:
                        points.append(a if t == 0 else b if t == 1 else (a[0] + dx * t, a[1] + dy * t))
                elif (c[0] - a[0]) * dy - (c[1] - a[1]) * dx == 0:
                    square = dx * dx + dy * dy
                    t0 = ((c[0] - a[0]) * dx + (c[1] - a[1]) * dy) / square
                    t1 = ((d[0] - a[0]) * dx + (d[1] - a[1]) * dy) / square
                    low, high = max(0.0, min(t0, t1)), min(1.0, max(t0, t1))
                    if low < high:
                        shared.append(((a[0] + dx * low, a[1] + dy * low), (a[0] + dx * high, a[1] + dy * high)))
                    elif low == high:
                        points.append((a[0] + dx * low, a[1] + dy * low))
        candidates = list(points)
        for a, b in shared:
            candidates += [a, b]
            dx, dy = b[0] - a[0], b[1] - a[1]
            for vertex in self.line:
                t = ((vertex[0] - a[0]) * dx + (vertex[1] - a[1]) * dy) / (dx * dx + dy * dy)
                if 0 < t < 1:
                    candidates.append((a[0] + dx * t, a[1] + dy * t))
            candidates += [(a[0] + dx * t, a[1] + dy * t) for t in cuts_of(a, b, self.line)]
        if not candidates:
            return None
        return (min(candidates, key=lambda point: self.project(point)[1]), len(points),
                sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in shared))
