"""The Level II reader on volumes written here, byte by byte. Nothing in them is a radar observation.

The writer below places each field the reader returns at the byte offset
Table III of the RDA/RPG document gives it, one field at a time, and fills the
rest of the radial header with a byte no field holds. It does not use the
structure of the reader. One more test reads archived volumes where a
directory holds them.
"""
import datetime
import gzip
import hashlib
import os
import re
import struct
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from atlas import level2

ROOT = Path(__file__).resolve().parents[1]
NOTE = ROOT / "docs" / "bridge-creek-moore-radar-track.md"
VOLUME_ROW = re.compile(
    r"^\| `(KTLX\d{8}_\d{6})` \| ([\d,]+) \| `([0-9a-f]{64})` \| ([\d,]+) \| (\d\d:\d\d:\d\d) to \d\d:\d\d:\d\d \|$",
    re.MULTILINE)
MAY_3_1999 = 10715
UTC = datetime.timezone.utc


def coded(degrees):
    """The 16 bit code of an angle that is a whole count of 180/4096 of a degree."""
    steps = degrees / (180.0 / 4096.0)
    assert steps == int(steps), degrees
    return int(steps) * 8


def record(kind, message, *, days=MAY_3_1999, milliseconds=0):
    """One record of 2,432 bytes: a channel header, a message header and the message, filled out with zeros."""
    header = struct.pack(">HBBHHIHH", (16 + len(message)) // 2, 0, kind, 0, days, milliseconds, 1, 1)
    out = bytes(12) + header + message
    assert len(out) <= 2432
    return out + bytes(2432 - len(out))


def radial(*, milliseconds=83_816_000, days=MAY_3_1999, azimuth=90.0, azimuth_number=1, status=1, elevation=0.0,
           elevation_number=2, unambiguous=1150, surveillance_first=0, doppler_first=-375, surveillance_gate=1000,
           doppler_gate=250, resolution=2, pattern=11, nyquist=2610, reflectivity=b"", velocity=b"", width=b"",
           pointers=None, counts=None):
    """A radial message. The moments follow the header in the order reflectivity, velocity, width."""
    at_reflectivity = 100 if reflectivity else 0
    at_velocity = 100 + len(reflectivity) if velocity else 0
    at_width = 100 + len(reflectivity) + len(velocity) if width else 0
    surveillance_count, doppler_count = counts or (len(reflectivity), len(velocity) or len(width))
    at_reflectivity, at_velocity, at_width = pointers or (at_reflectivity, at_velocity, at_width)
    head = bytearray(b"\xa5" * 100)
    for offset, form, value in (
            (0, ">I", milliseconds), (4, ">H", days), (6, ">h", unambiguous), (8, ">H", coded(azimuth)),
            (10, ">H", azimuth_number), (12, ">H", status), (14, ">H", coded(elevation)), (16, ">H", elevation_number),
            (18, ">h", surveillance_first), (20, ">h", doppler_first), (22, ">H", surveillance_gate),
            (24, ">H", doppler_gate), (26, ">H", surveillance_count), (28, ">H", doppler_count),
            (36, ">H", at_reflectivity), (38, ">H", at_velocity), (40, ">H", at_width), (42, ">H", resolution),
            (44, ">H", pattern), (60, ">h", nyquist)):
        struct.pack_into(form, head, offset, value)
    return bytes(head) + reflectivity + velocity + width


def volume(records, *, name=b"ARCHIVE2.001", days=MAY_3_1999, milliseconds=83_793_000, station=bytes(4)):
    return name + struct.pack(">II", days, milliseconds) + station + b"".join(records)


class HeaderTests(unittest.TestCase):
    def test_the_header_gives_the_name_the_time_and_the_station_bytes(self):
        read = level2.read_volume(volume([], name=b"ARCHIVE2.427", station=b"KTLX"))
        self.assertEqual(read.name, "ARCHIVE2.427")
        self.assertEqual(read.time, datetime.datetime(1999, 5, 3, 23, 16, 33, tzinfo=UTC))
        self.assertEqual(read.station, b"KTLX")
        self.assertEqual((read.records, read.left_over_bytes, read.radials, read.other_messages), (0, 0, (), {}))

    def test_day_1_is_january_1_1970(self):
        read = level2.read_volume(volume([], days=1, milliseconds=1))
        self.assertEqual(read.time, datetime.datetime(1970, 1, 1, 0, 0, 0, 1000, tzinfo=UTC))

    def test_a_later_layout_a_wrong_name_a_short_header_and_an_empty_file_are_refused(self):
        whole = volume([])
        cases = [volume([], name=b"AR2V0006.427"), volume([], name=b"ARCHIVES.001"),
                 volume([], name=b"ARCHIVE2.\xff\xfe\x80"), volume([], name=b"ARCHIVE2.\x00\x00\x00"),
                 whole[:23], whole[:13], whole[:12], b""]
        for raw in cases:
            with self.subTest(raw=raw[:12], length=len(raw)), self.assertRaisesRegex(ValueError, "layout of 1999"):
                level2.read_volume(raw)
        self.assertEqual(level2.read_volume(whole[:24]).records, 0)

    def test_a_header_time_beyond_the_calendar_is_refused(self):
        for days, milliseconds in ((3_000_000, 0), (0xFFFFFFFF, 0), (2_932_897, 0xFFFFFFFF)):
            with self.subTest(days=days), self.assertRaisesRegex(ValueError, "holds no time"):
                level2.read_volume(volume([], days=days, milliseconds=milliseconds))

    def test_the_size_and_the_hash_are_those_of_the_bytes_given(self):
        plain = volume([record(1, radial(velocity=bytes([129, 130])))])
        packed = gzip.compress(plain)
        for raw in (plain, packed):
            read = level2.read_volume(raw)
            self.assertEqual((read.size, read.sha256), (len(raw), hashlib.sha256(raw).hexdigest()))
        self.assertEqual(level2.read_volume(plain).radials, level2.read_volume(packed).radials)


class RadialTests(unittest.TestCase):
    def read_one(self, **fields):
        read = level2.read_volume(volume([record(1, radial(**fields))]))
        self.assertEqual(len(read.radials), 1)
        return read.radials[0]

    def test_every_field_the_reader_returns_is_read_from_its_place(self):
        got = self.read_one(
            milliseconds=83_816_537, azimuth=260.419921875, azimuth_number=212, status=4, elevation=0.439453125,
            elevation_number=3, unambiguous=1150, surveillance_first=-500, doppler_first=-375, surveillance_gate=1000,
            doppler_gate=250, resolution=2, pattern=11, nyquist=2819, reflectivity=bytes([2, 66, 255]),
            velocity=bytes([0, 1, 2, 129, 255]), width=bytes([9, 8, 7, 6, 5]))
        self.assertEqual(got, level2.Radial(
            time=datetime.datetime(1999, 5, 3, 23, 16, 56, 537000, tzinfo=UTC), azimuth=260.419921875,
            azimuth_number=212, status=4, elevation=0.439453125, elevation_number=3, unambiguous_range_km=115.0,
            surveillance_first_gate_m=-500, surveillance_gate_m=1000, doppler_first_gate_m=-375, doppler_gate_m=250,
            velocity_resolution=2, volume_coverage_pattern=11, nyquist_velocity=28.19,
            reflectivity=bytes([2, 66, 255]), velocity=bytes([0, 1, 2, 129, 255]),
            spectrum_width=bytes([9, 8, 7, 6, 5])))

    def test_a_coded_angle_counts_steps_of_180_over_4096(self):
        self.assertEqual(level2.angle(8), 180.0 / 4096.0)
        self.assertEqual(level2.angle(0x4000), 90.0)
        self.assertEqual(level2.angle(0xFFF8), 360.0 - 180.0 / 4096.0)
        got = self.read_one(azimuth=359.9560546875, elevation=19.51171875)
        self.assertEqual((got.azimuth, got.elevation), (359.9560546875, 19.51171875))

    def test_the_radial_time_is_its_own_and_not_that_of_the_message_header(self):
        raw = volume([record(1, radial(milliseconds=5_000, days=MAY_3_1999 + 1), days=1, milliseconds=7)])
        self.assertEqual(level2.read_volume(raw).radials[0].time,
                         datetime.datetime(1999, 5, 4, 0, 0, 5, tzinfo=UTC))

    def test_a_moment_without_a_pointer_is_empty(self):
        got = self.read_one(reflectivity=bytes([40, 41]))
        self.assertEqual((got.reflectivity, got.velocity, got.spectrum_width), (bytes([40, 41]), b"", b""))
        got = self.read_one(velocity=bytes([129]), width=bytes([20]))
        self.assertEqual((got.reflectivity, got.velocity, got.spectrum_width), (b"", bytes([129]), bytes([20])))

    def test_the_longest_radial_of_the_layout_fills_its_message(self):
        got = self.read_one(reflectivity=bytes(range(200, 204)) * 115, velocity=bytes([131]) * 920,
                            width=bytes([17]) * 919 + bytes([18]))
        self.assertEqual((len(got.reflectivity), len(got.velocity), len(got.spectrum_width)), (460, 920, 920))
        self.assertEqual((got.reflectivity[-1], got.velocity[0], got.velocity[-1], got.spectrum_width[-1]),
                         (203, 131, 131, 18))

    def test_gates_outside_the_data_of_the_message_are_refused(self):
        cases = {
            "velocity": dict(velocity=bytes(4), pointers=(0, 2396, 0), counts=(0, 5)),
            "reflectivity": dict(reflectivity=bytes(4), pointers=(2399, 0, 0), counts=(2, 0)),
            "spectrum width": dict(width=bytes(4), pointers=(0, 0, 99), counts=(0, 4)),
        }
        for what, fields in cases.items():
            with self.subTest(what=what), self.assertRaisesRegex(ValueError, f"The {what} gates"):
                level2.read_volume(volume([record(1, radial(**fields))]))
        last = self.read_one(velocity=bytes(4), pointers=(0, 2396, 0), counts=(0, 4))
        self.assertEqual(last.velocity, bytes(4))
        first = self.read_one(width=bytes([7, 8]), pointers=(0, 0, 100), counts=(0, 2))
        self.assertEqual(first.spectrum_width, bytes([7, 8]))


class RecordTests(unittest.TestCase):
    def setUp(self):
        self.records = [
            record(2, b"\x01" * 40),
            record(1, radial(elevation_number=1, azimuth=11.25, azimuth_number=1, status=3, reflectivity=bytes([70]))),
            record(1, radial(elevation_number=1, azimuth=22.5, azimuth_number=2, status=2, reflectivity=bytes([71]))),
            record(2, b"\x01" * 40),
            record(1, radial(elevation_number=2, azimuth=33.75, azimuth_number=9, status=0, velocity=bytes([140]))),
            record(5, b""),
            record(1, radial(elevation_number=2, azimuth=45.0, azimuth_number=4, status=4, velocity=bytes([141]))),
        ]

    def test_other_messages_are_counted_by_type_and_not_read_as_radials(self):
        read = level2.read_volume(volume(self.records))
        self.assertEqual(read.records, 7)
        self.assertEqual(read.other_messages, {2: 2, 5: 1})
        self.assertEqual([one.azimuth for one in read.radials], [11.25, 22.5, 33.75, 45.0])

    def test_sweeps_follow_the_elevation_number_and_keep_the_order_of_the_file(self):
        by_number = level2.sweeps(level2.read_volume(volume(self.records)))
        self.assertEqual(list(by_number), [1, 2])
        self.assertEqual([[one.azimuth_number for one in rays] for rays in by_number.values()], [[1, 2], [9, 4]])
        self.assertEqual([one.status for one in by_number[2]], [0, 4])

    def test_a_volume_cut_inside_a_record_gives_its_whole_records_and_the_bytes_left_over(self):
        whole = volume(self.records)
        for packed in (False, True):
            cut = whole[:-2432 + 228]
            read = level2.read_volume(gzip.compress(cut) if packed else cut)
            with self.subTest(packed=packed):
                self.assertEqual((read.records, read.left_over_bytes), (6, 228))
                self.assertEqual([one.azimuth for one in read.radials], [11.25, 22.5, 33.75])
        self.assertEqual(level2.read_volume(whole).left_over_bytes, 0)
        self.assertEqual(level2.read_volume(whole[:24 + 100]).records, 0)

    def test_a_gzip_file_of_several_members_is_read_whole(self):
        whole = volume(self.records)
        parts = gzip.compress(whole[:3000]) + gzip.compress(whole[3000:9000]) + gzip.compress(whole[9000:])
        read = level2.read_volume(parts)
        self.assertEqual((read.records, read.left_over_bytes), (7, 0))
        self.assertEqual(read.radials, level2.read_volume(whole).radials)

    def test_a_cut_or_damaged_gzip_stream_is_refused(self):
        packed = gzip.compress(volume(self.records))
        middle = len(packed) // 2
        cases = {
            "cut": packed[:-1],
            "cut early": packed[:20],
            "two bytes": b"\x1f\x8b",
            "bytes after the stream": packed + b"garbage!",
            "unknown method": b"\x1f\x8b\x07" + bytes(30),
            "no such block type": packed[:10] + b"\xff" + packed[11:],
            "changed in the middle": packed[:middle] + bytes([packed[middle] ^ 0xFF]) + packed[middle + 1:],
            "changed check": packed[:-8] + bytes([packed[-8] ^ 0xFF]) + packed[-7:],
        }
        for what, raw in cases.items():
            with self.subTest(what=what), self.assertRaisesRegex(ValueError, "cut or damaged"):
                level2.read_volume(raw)

    def test_a_volume_larger_than_the_limit_is_refused(self):
        raw = volume(self.records)
        with mock.patch.object(level2, "MAXIMUM_VOLUME_BYTES", len(raw) - 1):
            for given in (raw, gzip.compress(raw)):
                with self.assertRaisesRegex(ValueError, "larger than the reader accepts"):
                    level2.read_volume(given)
        with mock.patch.object(level2, "MAXIMUM_VOLUME_BYTES", len(raw)):
            self.assertEqual(level2.read_volume(raw).records, 7)
            self.assertEqual(level2.read_volume(gzip.compress(raw)).records, 7)

    def test_a_file_is_read_like_its_bytes_and_refused_above_the_limit(self):
        raw = volume(self.records)
        with tempfile.TemporaryDirectory() as directory:
            for name, given in (("plain", raw), ("packed.gz", gzip.compress(raw))):
                path = Path(directory) / name
                path.write_bytes(given)
                self.assertEqual(level2.read_volume_file(path), level2.read_volume(given))
            with mock.patch.object(level2, "MAXIMUM_VOLUME_BYTES", len(raw) - 1):
                with self.assertRaisesRegex(ValueError, "larger than the reader accepts"):
                    level2.read_volume_file(Path(directory) / "plain")
            with mock.patch.object(level2, "MAXIMUM_VOLUME_BYTES", len(raw)):
                self.assertEqual(level2.read_volume_file(Path(directory) / "plain").records, 7)


class StoredValueTests(unittest.TestCase):
    def test_velocity_in_half_meter_steps(self):
        self.assertEqual([level2.velocity_ms(value, 2) for value in (2, 128, 129, 130, 255)],
                         [-63.5, -0.5, 0.0, 0.5, 63.0])

    def test_velocity_in_one_meter_steps(self):
        self.assertEqual([level2.velocity_ms(value, 4) for value in (2, 129, 255)], [-127.0, 0.0, 126.0])

    def test_the_two_flag_values_are_no_velocity_and_no_reflectivity(self):
        for value in (level2.BELOW_THRESHOLD, level2.RANGE_FOLDED):
            self.assertIsNone(level2.velocity_ms(value, 2))
            self.assertIsNone(level2.velocity_ms(value, 4))
            self.assertIsNone(level2.reflectivity_dbz(value))
        self.assertEqual((level2.BELOW_THRESHOLD, level2.RANGE_FOLDED), (0, 1))

    def test_an_unknown_resolution_code_is_refused_even_for_a_flag_value(self):
        for code in (0, 3):
            for value in (0, 1, 129):
                with self.subTest(code=code, value=value):
                    with self.assertRaisesRegex(ValueError, f"resolution code {code}"):
                        level2.velocity_ms(value, code)

    def test_reflectivity_in_half_decibel_steps(self):
        self.assertEqual([level2.reflectivity_dbz(value) for value in (2, 66, 67, 255)], [-32.0, 0.0, 0.5, 94.5])


class NoteTableTests(unittest.TestCase):
    """The table of volumes in the design note, and the archived volumes where a directory holds them."""

    @classmethod
    def setUpClass(cls):
        cls.rows = VOLUME_ROW.findall(NOTE.read_text(encoding="utf-8"))

    def test_the_table_of_the_note_is_found_with_its_20_volumes_in_order_of_time(self):
        names = [row[0] for row in self.rows]
        self.assertEqual(len(names), 20)
        self.assertEqual(names, sorted(set(names)))
        self.assertEqual((names[0], names[-1]), ("KTLX19990503_231633", "KTLX19990504_005204"))

    def test_the_archived_volumes_read_as_the_note_says(self):
        directory = os.environ.get("ATLAS_LEVEL2_VOLUMES")
        if not directory:
            self.skipTest("ATLAS_LEVEL2_VOLUMES names no directory with the 20 KTLX volumes of the note")
        self.assertTrue(Path(directory).is_dir(), "ATLAS_LEVEL2_VOLUMES does not name a directory")
        for name, size, sha256, records, first in self.rows:
            with self.subTest(volume=name):
                read = level2.read_volume_file(Path(directory) / f"{name}.gz")
                self.assertEqual((read.size, read.sha256), (int(size.replace(",", "")), sha256))
                self.assertEqual(read.records, int(records.replace(",", "")))
                self.assertEqual(read.left_over_bytes, 228 if name == "KTLX19990504_000725" else 0)
                self.assertEqual((read.name[:9], read.station), ("ARCHIVE2.", bytes(4)))
                self.assertEqual(set(read.other_messages), {2})
                self.assertEqual(read.time.strftime("KTLX%Y%m%d_%H%M%S"), name)
                self.assertEqual({one.volume_coverage_pattern for one in read.radials}, {11})
                by_number = level2.sweeps(read)
                self.assertEqual(list(by_number), list(range(1, 17)))
                lowest = by_number[1]
                self.assertEqual({(len(one.reflectivity), one.surveillance_gate_m, len(one.velocity))
                                  for one in lowest}, {(460, 1000, 0)})
                doppler = by_number[2]
                self.assertEqual(len(doppler), 368 if name == "KTLX19990503_232134" else 367)
                self.assertEqual({(len(one.velocity), len(one.spectrum_width), one.doppler_gate_m,
                                   one.doppler_first_gate_m, one.velocity_resolution, len(one.reflectivity))
                                  for one in doppler}, {(920, 920, 250, -375, 2, 0)})
                self.assertEqual({one.nyquist_velocity for one in doppler},
                                 {28.19 if name == "KTLX19990503_232134" else 26.1})
                self.assertLessEqual({round(one.elevation, 3) for one in doppler}, {0.439, 0.483})
                nearest = doppler[0].time + datetime.timedelta(milliseconds=500)
                self.assertEqual(nearest.strftime("%H:%M:%S"), first)
                if name == "KTLX19990503_235621":
                    valid = [sum(value > 1 for one in read.radials for value in getattr(one, moment))
                             for moment in ("reflectivity", "velocity")]
                    self.assertEqual(valid, [339_597, 1_305_119])


if __name__ == "__main__":
    unittest.main()
