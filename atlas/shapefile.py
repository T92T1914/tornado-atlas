"""A small reader for zipped ESRI shapefiles of lines and polygons, in the standard library.

It reads the one layer of an archive with its attribute rows. It is not a
general shapefile importer. It keeps longitude and latitude as the file holds
them and drops measures and heights.
"""
from __future__ import annotations

import struct
import zipfile

LINE_AND_POLYGON_KINDS = (3, 5, 13, 15, 23, 25)
MAXIMUM_MEMBER_BYTES = 256 * 1024 * 1024


def read_attributes(raw):
    count, header_length, record_length = struct.unpack("<IHH", raw[4:12])
    fields, position = [], 32
    while raw[position] != 0x0D:
        fields.append((raw[position:position + 11].split(b"\x00")[0].decode("ascii"), raw[position + 16]))
        position += 32
    rows = []
    for index in range(count):
        record = raw[header_length + index * record_length:header_length + (index + 1) * record_length]
        offset, row = 1, {}
        for name, length in fields:
            row[name] = record[offset:offset + length].decode("latin-1").strip()
            offset += length
        rows.append(row)
    return rows


def read_shapes(raw):
    shapes, position = [], 100
    while position < len(raw):
        _, length = struct.unpack(">ii", raw[position:position + 8])
        if length < 2:
            raise ValueError("Invalid shape record length")
        body = raw[position + 8:position + 8 + 2 * length]
        if len(body) != 2 * length:
            raise ValueError("Invalid shape record length")
        position += 8 + 2 * length
        kind = struct.unpack("<i", body[:4])[0]
        if kind == 0:
            shapes.append([])
            continue
        if kind not in LINE_AND_POLYGON_KINDS:
            raise ValueError(f"Unsupported shape type {kind}")
        part_count, point_count = struct.unpack("<ii", body[36:44])
        starts = list(struct.unpack(f"<{part_count}i", body[44:44 + 4 * part_count])) + [point_count]
        base = 44 + 4 * part_count
        values = struct.unpack(f"<{2 * point_count}d", body[base:base + 16 * point_count])
        points = list(zip(values[0::2], values[1::2]))
        shapes.append([points[first:last] for first, last in zip(starts, starts[1:])])
    return shapes


def read_layer(path):
    """Every record of the one layer in the archive, as its attribute row and its parts.

    The archive is given as a path or as an open binary file.
    """
    with zipfile.ZipFile(path) as archive:
        members = {suffix: [info for info in archive.infolist() if info.filename.lower().endswith(suffix)] for suffix in (".shp", ".dbf")}
        if any(len(found) != 1 or found[0].file_size > MAXIMUM_MEMBER_BYTES for found in members.values()):
            raise ValueError("Expected one bounded layer in the archive")
        shapes = read_shapes(archive.read(members[".shp"][0]))
        rows = read_attributes(archive.read(members[".dbf"][0]))
    if len(shapes) != len(rows):
        raise ValueError("Shape and attribute counts differ")
    return list(zip(rows, shapes))
