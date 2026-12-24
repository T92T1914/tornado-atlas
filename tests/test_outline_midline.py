"""The plane geometry behind a computed midline, on shapes whose answers are known."""
import math
import unittest

from atlas.outline_midline import (Midline, Outline, Plane, at, inside, lengths, line_to_lines, merge, shared_border,
                                   smooth, split, union_boundary)


def rectangle(width, height, step):
    """A closed ring around a rectangle with a vertex every step along its long sides."""
    bottom = [(float(x), 0.0) for x in range(0, width + 1, step)]
    top = [(float(x), float(height)) for x in range(width, -1, -step)]
    return bottom + top + [bottom[0]]


def square(x, y, size):
    return [(x, y), (x + size, y), (x + size, y + size), (x, y + size), (x, y)]


def total(lines):
    return sum(lengths(line)[-1] for line in lines)


class PlaneTests(unittest.TestCase):
    def test_degree_lengths_at_the_origin_of_the_a9_plane(self):
        plane = Plane(-97.654, 35.297)
        self.assertAlmostEqual(plane.east, 90957.093, places=3)
        self.assertAlmostEqual(plane.north, 110946.023, places=3)

    def test_the_plane_maps_there_and_back(self):
        plane = Plane(-97.654, 35.297)
        self.assertEqual(plane.to_xy(-97.654, 35.297), (0.0, 0.0))
        x, y = plane.to_xy(-97.5, 35.4)
        self.assertGreater(x, 0)
        self.assertGreater(y, 0)
        longitude, latitude = plane.to_ll(x, y)
        self.assertAlmostEqual(longitude, -97.5, places=12)
        self.assertAlmostEqual(latitude, 35.4, places=12)

    def test_a_straight_segment_stays_straight(self):
        plane = Plane(10.0, 50.0)
        a, b = plane.to_xy(10.1, 50.1), plane.to_xy(10.3, 50.5)
        middle = plane.to_xy(10.2, 50.3)
        self.assertAlmostEqual(middle[0], (a[0] + b[0]) / 2, places=6)
        self.assertAlmostEqual(middle[1], (a[1] + b[1]) / 2, places=6)


class LineTests(unittest.TestCase):
    def test_distance_along_a_line(self):
        line = [(0.0, 0.0), (3.0, 4.0), (3.0, 10.0)]
        self.assertEqual(lengths(line), [0.0, 5.0, 11.0])
        self.assertEqual(at(line, lengths(line), 2.5), (1.5, 2.0))
        self.assertEqual(at(line, lengths(line), 8.0), (3.0, 7.0))
        self.assertEqual(at(line, lengths(line), -1.0), (0.0, 0.0))
        self.assertEqual(at(line, lengths(line), 99.0), (3.0, 10.0))

    def test_smoothing_is_cut_short_at_the_ends(self):
        points = [(0.0, 0.0), (1.0, 3.0), (2.0, 0.0), (3.0, 3.0)]
        self.assertEqual(smooth(points, 1), [(0.5, 1.5), (1.0, 1.0), (2.0, 2.0), (2.5, 1.5)])

    def test_split_keeps_the_part_inside_or_the_parts_outside(self):
        ring, line = square(0.0, 0.0, 10.0), [(-5.0, 5.0), (5.0, 5.0), (15.0, 5.0)]
        self.assertEqual(split(line, ring, True), [[(0.0, 5.0), (5.0, 5.0), (10.0, 5.0)]])
        self.assertEqual(split(line, ring, False), [[(-5.0, 5.0), (0.0, 5.0)], [(10.0, 5.0), (15.0, 5.0)]])
        self.assertTrue(inside(ring, 5.0, 5.0))
        self.assertFalse(inside(ring, 15.0, 5.0))

    def test_merge_joins_two_pieces_at_a_shared_end_and_leaves_a_fork_alone(self):
        self.assertEqual(merge([[(0, 0), (1, 0)], [(2, 0), (1, 0)]]), [[(0, 0), (1, 0), (2, 0)]])
        fork = [[(0, 0), (1, 0)], [(1, 0), (2, 0)], [(1, 0), (1, 1)]]
        self.assertEqual(len(merge(fork)), 3)

    def test_the_boundary_of_a_union_drops_what_lies_inside_another_ring(self):
        apart = union_boundary([square(0.0, 0.0, 10.0), square(20.0, 0.0, 10.0)])
        self.assertAlmostEqual(total(apart), 80.0)
        overlapping = union_boundary([square(0.0, 0.0, 10.0), square(5.0, 5.0, 10.0)])
        self.assertAlmostEqual(total(overlapping), 60.0)
        # A ring drawn inside another, as a file draws a hole, adds nothing to the boundary of the union.
        self.assertAlmostEqual(total(union_boundary([square(0.0, 0.0, 10.0), square(4.0, 4.0, 2.0)])), 40.0)

    def test_a_shared_border_is_the_run_of_vertices_two_areas_share(self):
        west = [(0.0, 0.0), (10.0, 0.0), (10.0, 5.0), (10.0, 10.0), (0.0, 10.0), (0.0, 0.0)]
        east = [(10.0, 0.0), (20.0, 0.0), (20.0, 10.0), (10.0, 10.0), (10.0, 5.0), (10.0, 0.0)]
        self.assertEqual(shared_border([west], [east]), [[(10.0, 0.0), (10.0, 5.0), (10.0, 10.0)]])
        self.assertEqual(shared_border([west], [square(30.0, 0.0, 10.0)]), [])

    def test_the_distance_between_lines_is_zero_where_they_cross(self):
        self.assertEqual(line_to_lines([(0.0, 0.0), (10.0, 0.0)], [[(5.0, -1.0), (5.0, 1.0)]]), 0.0)
        self.assertEqual(line_to_lines([(0.0, 0.0), (10.0, 0.0)], [[(0.0, 3.0), (10.0, 3.0)], [(0.0, 7.0), (10.0, 7.0)]]), 3.0)


class OutlineTests(unittest.TestCase):
    def setUp(self):
        self.outline = Outline(rectangle(4000, 400, 100), 6000.0)

    def test_an_outline_is_one_closed_ring(self):
        with self.assertRaises(ValueError):
            Outline([(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)], 10.0)

    def test_the_chord_runs_from_side_to_side_at_right_angles(self):
        low, high = self.outline.chord((2000.0, 150.0), (1.0, 0.0))
        self.assertEqual(sorted((low, high)), [(2000.0, 0.0), (2000.0, 400.0)])
        self.assertIsNone(Outline(square(0.0, 0.0, 10.0), 5.0).chord((100.0, 100.0), (1.0, 0.0)))

    def test_the_chord_is_the_piece_nearest_the_point_where_the_cut_meets_the_outline_twice(self):
        # A ring shaped like the letter U. A cut across both arms meets it in two pieces.
        ring = [(0.0, 0.0), (30.0, 0.0), (30.0, 30.0), (20.0, 30.0), (20.0, 10.0), (10.0, 10.0), (10.0, 30.0), (0.0, 30.0), (0.0, 0.0)]
        outline = Outline(ring, 100.0)
        self.assertEqual(sorted(outline.chord((4.0, 20.0), (0.0, 1.0))), [(0.0, 20.0), (10.0, 20.0)])
        self.assertEqual(sorted(outline.chord((27.0, 20.0), (0.0, 1.0))), [(20.0, 20.0), (30.0, 20.0)])

    def test_the_tips_are_the_two_vertices_farthest_apart_with_the_western_one_first(self):
        first, second, apart = self.outline.tips()
        ends = (self.outline.ring[first], self.outline.ring[second])
        self.assertIn(ends, (((0.0, 0.0), (4000.0, 400.0)), ((0.0, 400.0), (4000.0, 0.0))))
        self.assertAlmostEqual(apart, math.hypot(4000.0, 400.0))

    def test_the_midline_of_a_long_rectangle_keeps_to_its_middle(self):
        line = self.outline.midline(401, 25, 9, 3)
        self.assertEqual(len(line), 401)
        first, second, _ = self.outline.tips()
        self.assertEqual((line[0], line[-1]), (self.outline.ring[first], self.outline.ring[second]))
        # Away from the two corners it starts and ends on, the line is the center line of the rectangle.
        middle = [point for point in line if 600.0 <= point[0] <= 3400.0]
        self.assertGreater(len(middle), 250)
        self.assertLess(max(abs(point[1] - 200.0) for point in middle), 1.0)
        self.assertTrue(all(0.0 <= point[1] <= 400.0 and 0.0 <= point[0] <= 4000.0 for point in line))
        self.assertTrue(all(later[0] > earlier[0] for earlier, later in zip(line, line[1:])))


class MidlineTests(unittest.TestCase):
    def setUp(self):
        outline = Outline(rectangle(4000, 400, 100), 6000.0)
        self.midline = Midline(outline, [(float(x), 200.0) for x in range(0, 4001, 50)])

    def test_projection_gives_the_distance_along_and_the_distance_from_the_midline(self):
        self.assertEqual(self.midline.length, 4000.0)
        self.assertEqual(self.midline.project((1234.0, 260.0)), (1234.0, 60.0))
        self.assertEqual(self.midline.project((-30.0, 200.0)), (0.0, 30.0))

    def test_the_width_is_the_chord_across_the_midline(self):
        self.assertAlmostEqual(self.midline.width_at(2000.0), 400.0, places=9)
        widths = self.midline.widths(1000.0, 1100.0)
        self.assertEqual(len(widths), 11)
        self.assertTrue(all(abs(width - 400.0) < 1e-9 for width in widths))

    def test_a_line_across_the_outline_is_placed_at_the_middle_of_its_piece_inside(self):
        slanted = [(900.0, -100.0), (1100.0, 500.0)]
        (piece,) = self.midline.pieces([slanted])
        self.assertAlmostEqual(piece["along_m"], 1000.0)
        self.assertAlmostEqual(piece["middle_from_midline_m"], 0.0)
        self.assertAlmostEqual(piece["length_m"], math.hypot(400.0 / 3, 400.0))
        low, high = piece["range_m"]
        self.assertAlmostEqual(low, 1000.0 - 200.0 / 3)
        self.assertAlmostEqual(high, 1000.0 + 200.0 / 3)

    def test_pieces_come_in_order_along_the_midline_and_a_line_outside_gives_none(self):
        pieces = self.midline.pieces([[(3000.0, -10.0), (3000.0, 410.0)], [(500.0, -10.0), (500.0, 410.0)]])
        self.assertEqual([round(piece["along_m"]) for piece in pieces], [500, 3000])
        self.assertEqual(self.midline.pieces([[(5000.0, 0.0), (5000.0, 400.0)]]), [])

    def test_a_boundary_that_enters_the_outline_without_reaching_the_midline_still_has_a_middle(self):
        # The corner of an area that pokes 100 m into the outline from below.
        (piece,) = self.midline.pieces(union_boundary([square(1900.0, -100.0, 200.0)]))
        self.assertAlmostEqual(piece["along_m"], 2000.0)
        self.assertAlmostEqual(piece["length_m"], 400.0)
        self.assertAlmostEqual(piece["middle_from_midline_m"], 100.0)
        self.assertEqual([round(value) for value in piece["range_m"]], [1900, 2100])

    def test_the_runs_of_the_midline_inside_an_area(self):
        runs = self.midline.runs_inside([square(1000.0, 0.0, 400.0), square(2025.0, 100.0, 200.0)])
        self.assertEqual([[round(low, 6), round(high, 6)] for low, high in runs], [[1000.0, 1400.0], [2025.0, 2225.0]])
        self.assertEqual(self.midline.runs_inside([square(1000.0, 500.0, 100.0)]), [])

    def test_a_ring_inside_another_is_a_part_the_area_leaves_out(self):
        area = [square(1000.0, 0.0, 400.0), square(1100.0, 100.0, 200.0)]
        runs = self.midline.runs_inside(area)
        self.assertEqual([[round(low, 6), round(high, 6)] for low, high in runs], [[1000.0, 1100.0], [1300.0, 1400.0]])
        self.assertEqual([[round(low, 6), round(high, 6)] for low, high in self.midline.runs_inside(area[:1])], [[1000.0, 1400.0]])

    def test_two_roads_meet_at_the_point_nearest_the_midline(self):
        # The first road closes on the midline, so its second meeting with the other road is the nearer one.
        first, second = [[(0.0, 300.0), (4000.0, 220.0)]], [[(1500.0, 0.0), (1500.0, 400.0)], [(2500.0, 350.0), (2500.0, 150.0)]]
        point, points, shared = self.midline.meeting(first, second)
        self.assertEqual((points, shared), (2, 0.0))
        self.assertAlmostEqual(point[0], 2500.0)
        self.assertAlmostEqual(point[1], 250.0)
        self.assertIsNone(self.midline.meeting(first, [[(0.0, 350.0), (4000.0, 350.0)]]))

    def test_where_two_roads_share_a_length_every_point_of_it_counts(self):
        # The second road joins the first at 1,000 m, runs with it and leaves at 2,000 m. The shared length crosses the
        # midline between two of its vertices, so only the crossing itself gives the point.
        first = [[(0.0, 100.0), (1000.0, 100.0), (2000.0, 310.0), (4000.0, 310.0)]]
        second = [[(1000.0, 0.0), (1000.0, 100.0), (2000.0, 310.0), (2000.0, 400.0)]]
        point, _, shared = self.midline.meeting(first, second)
        self.assertAlmostEqual(shared, math.hypot(1000.0, 210.0))
        self.assertAlmostEqual(point[0], 1000.0 + 1000.0 * 100.0 / 210.0)
        self.assertAlmostEqual(point[1], 200.0)

    def test_a_shared_length_that_never_crosses_is_met_where_a_vertex_of_the_midline_comes_nearest(self):
        # The midline bends at (1000, 1000). The shared length passes 200 m above the bend and is farther away at both ends.
        bent = Midline(self.midline.outline, [(0.0, 0.0), (1000.0, 1000.0), (2000.0, 0.0)])
        road = [[(0.0, 1200.0), (2000.0, 1200.0)]]
        point, points, shared = bent.meeting(road, road)
        self.assertEqual((points, shared), (0, 2000.0))
        self.assertAlmostEqual(point[0], 1000.0)
        self.assertAlmostEqual(point[1], 1200.0)


if __name__ == "__main__":
    unittest.main()
