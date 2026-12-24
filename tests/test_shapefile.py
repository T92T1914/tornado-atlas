"""The shapefile reader on archives written here, record by record. Nothing in them is a source."""
import io
import struct
import tempfile
import unittest
import zipfile
from pathlib import Path

from atlas.shapefile import read_layer


def attributes(fields, rows):
    """A dBASE table with character fields of the given lengths."""
    header_length = 32 + 32 * len(fields) + 1
    record_length = 1 + sum(length for _, length in fields)
    out = bytearray(struct.pack("<B3BIHH20x", 3, 126, 12, 23, len(rows), header_length, record_length))
    for name, length in fields:
        out += name.encode("ascii").ljust(11, b"\x00") + b"C" + bytes(4) + bytes([length, 0]) + bytes(14)
    out += b"\x0d"
    for row in rows:
        out += b" " + b"".join(value.encode("latin-1").ljust(length) for value, (_, length) in zip(row, fields))
    return bytes(out)


def shape(kind, parts):
    """The body of one record, which is a line or a polygon with its parts, or an empty shape for kind 0."""
    if kind == 0:
        return struct.pack("<i", 0)
    points = [point for part in parts for point in part]
    starts, count = [], 0
    for part in parts:
        starts.append(count)
        count += len(part)
    body = struct.pack("<i4d2i", kind, 0.0, 0.0, 0.0, 0.0, len(parts), len(points))
    body += struct.pack(f"<{len(starts)}i", *starts)
    return body + b"".join(struct.pack("<2d", *point) for point in points)


def shapes(bodies, lengths=None):
    out = bytearray(100)
    for number, body in enumerate(bodies, 1):
        words = len(body) // 2 if lengths is None else lengths[number - 1]
        out += struct.pack(">ii", number, words) + body
    return bytes(out)


def archive(folder, members):
    path = Path(folder) / "layer.zip"
    with zipfile.ZipFile(path, "w") as file:
        for name, raw in members.items():
            file.writestr(name, raw)
    return path


ROAD = [[(-97.5, 35.25), (-97.4, 35.25)], [(-97.4, 35.25), (-97.4, 35.35), (-97.3, 35.35)]]
TOWN = [[(-97.6, 35.2), (-97.6, 35.3), (-97.5, 35.3), (-97.5, 35.2), (-97.6, 35.2)]]
FIELDS = [("FULLNAME", 20), ("LINEARID", 8)]
ROWS = [("SE 1st St", "1001"), ("", "1002"), ("Synthetic town", "1003")]


class ShapefileReaderTests(unittest.TestCase):
    def read(self, members):
        with tempfile.TemporaryDirectory() as folder:
            return read_layer(archive(folder, members))

    def test_a_layer_gives_each_row_with_its_parts_as_the_file_holds_them(self):
        layer = self.read({"folder/layer.shp": shapes([shape(3, ROAD), shape(0, None), shape(5, TOWN)]),
                           "folder/layer.dbf": attributes(FIELDS, ROWS), "folder/layer.prj": b"GEOGCS"})
        self.assertEqual([row for row, _ in layer], [{"FULLNAME": "SE 1st St", "LINEARID": "1001"}, {"FULLNAME": "", "LINEARID": "1002"},
                                                     {"FULLNAME": "Synthetic town", "LINEARID": "1003"}])
        self.assertEqual([parts for _, parts in layer], [ROAD, [], TOWN])

    def test_a_shape_with_heights_keeps_its_longitude_and_latitude(self):
        # Kind 13 is a line with heights. The heights follow the points and are not read.
        body = shape(13, ROAD) + struct.pack("<2d5d", 0.0, 1.0, *([7.0] * 5))
        layer = self.read({"layer.shp": shapes([body]), "layer.dbf": attributes(FIELDS, ROWS[:1])})
        self.assertEqual(layer[0][1], ROAD)

    def test_a_point_layer_is_refused(self):
        body = struct.pack("<i2d", 1, -97.5, 35.25)
        with self.assertRaisesRegex(ValueError, "Unsupported shape type 1"):
            self.read({"layer.shp": shapes([body]), "layer.dbf": attributes(FIELDS, ROWS[:1])})

    def test_an_archive_with_two_layers_or_none_is_refused(self):
        table, one = attributes(FIELDS, ROWS[:1]), shapes([shape(3, ROAD)])
        for members in ({"a.shp": one, "b.shp": one, "a.dbf": table}, {"a.dbf": table}, {"a.shp": one}):
            with self.assertRaisesRegex(ValueError, "Expected one bounded layer in the archive"):
                self.read(members)

    def test_rows_and_shapes_that_differ_in_number_are_refused(self):
        with self.assertRaisesRegex(ValueError, "Shape and attribute counts differ"):
            self.read({"layer.shp": shapes([shape(3, ROAD)]), "layer.dbf": attributes(FIELDS, ROWS[:2])})

    def test_a_record_length_that_cannot_hold_a_shape_is_refused(self):
        for words in (0, -4, 1):
            with self.assertRaisesRegex(ValueError, "Invalid shape record length"):
                self.read({"layer.shp": shapes([shape(3, ROAD)], lengths=[words]), "layer.dbf": attributes(FIELDS, ROWS[:1])})

    def test_a_record_that_claims_more_than_the_file_holds_is_refused(self):
        body = shape(3, ROAD)
        with self.assertRaisesRegex(ValueError, "Invalid shape record length"):
            self.read({"layer.shp": shapes([body], lengths=[len(body) // 2 + 8]), "layer.dbf": attributes(FIELDS, ROWS[:1])})

    def test_an_archive_can_be_given_as_bytes_already_read(self):
        with tempfile.TemporaryDirectory() as folder:
            path = archive(folder, {"layer.shp": shapes([shape(5, TOWN)]), "layer.dbf": attributes(FIELDS, ROWS[2:])})
            self.assertEqual(read_layer(io.BytesIO(path.read_bytes())), read_layer(path))


if __name__ == "__main__":
    unittest.main()
