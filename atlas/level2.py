"""A reader for WSR-88D Level II volumes in the layout of 1999, in the standard library.

A volume of that year is a header of 24 bytes and then records of 2,432 bytes.
Each record is a channel header of 12 bytes, a message header of 16 bytes, a
message of up to 2,400 bytes and 4 bytes after it. Message Type 1 is one
radial, with a header of 100 bytes and one stored byte for each gate of
reflectivity, velocity and spectrum width.

The reader returns what the file holds: the angles, the times, the gate
geometry and the stored bytes. It unfolds no velocity and places nothing. It
does not read the volumes of later years, whose header begins `AR2V`.

The layout of the radial follows Table III of the Interface Control Document
for the RDA/RPG of the Radar Operations Center, document 2620002AA, and the
scaling of a stored byte follows its Table III-E. The record of 2,432 bytes
follows the Interface Control Document for the Archive II/User, document
2620010J. That document no longer lists a header that begins `ARCHIVE2.`, so
`docs/bridge-creek-moore-radar-track.md` also records a comparison of the
values read this way with those of a second reader.
"""
from __future__ import annotations

import datetime
import gzip
import hashlib
import io
import struct
import zlib
from typing import NamedTuple

HEADER_BYTES = 24
RECORD_BYTES = 2432
CHANNEL_HEADER_BYTES = 12
MESSAGE_HEADER = struct.Struct(">HBBHHIHH")
RADIAL_HEADER = struct.Struct(">IHhHHHHHhhHHHHHfHHHHH8s2s2s2shhhH32s")
RADIAL_MESSAGE = 1
RADIAL_MESSAGE_BYTES = 2400
MESSAGE_START = CHANNEL_HEADER_BYTES + MESSAGE_HEADER.size
MAXIMUM_VOLUME_BYTES = 64 * 1024 * 1024
BELOW_THRESHOLD = 0
RANGE_FOLDED = 1
VELOCITY_STEPS = {2: 0.5, 4: 1.0}
EPOCH = datetime.datetime(1970, 1, 1, tzinfo=datetime.timezone.utc)

assert MESSAGE_HEADER.size == 16 and RADIAL_HEADER.size == 100


class Radial(NamedTuple):
    """One radial as its message gives it. The three moments are the stored bytes, one for each gate.

    The angles run from 0 to 360 degrees as coded. An elevation below the
    horizon is not turned into a negative angle.
    """

    time: datetime.datetime
    azimuth: float
    azimuth_number: int
    status: int
    elevation: float
    elevation_number: int
    unambiguous_range_km: float
    surveillance_first_gate_m: int
    surveillance_gate_m: int
    doppler_first_gate_m: int
    doppler_gate_m: int
    velocity_resolution: int
    volume_coverage_pattern: int
    nyquist_velocity: float
    reflectivity: bytes
    velocity: bytes
    spectrum_width: bytes


class Volume(NamedTuple):
    """One volume. `left_over_bytes` counts what follows the last whole record of a file that was cut."""

    name: str
    time: datetime.datetime
    station: bytes
    size: int
    sha256: str
    records: int
    left_over_bytes: int
    radials: tuple
    other_messages: dict


def angle(code):
    """Degrees of a coded angle of 16 bits, whose unit is 180/32768 of a degree."""
    return (code / 8.0) * (180.0 / 4096.0)


def moment(days, milliseconds):
    """The time of a day count, where January 1, 1970 is day 1, and milliseconds of that day in UTC."""
    return EPOCH + datetime.timedelta(days=days - 1, milliseconds=milliseconds)


def unpack(raw):
    """The bytes of a volume, out of gzip where the file is one.

    A volume larger than the limit is refused, packed or unpacked, and so is
    a gzip stream that is cut or damaged.
    """
    if len(raw) > MAXIMUM_VOLUME_BYTES:
        raise ValueError("The volume is larger than the reader accepts")
    if raw[:2] != b"\x1f\x8b":
        return raw
    try:
        with gzip.GzipFile(fileobj=io.BytesIO(raw)) as stream:
            data = stream.read(MAXIMUM_VOLUME_BYTES + 1)
    except (EOFError, OSError, zlib.error) as error:
        raise ValueError("The gzip stream of the volume is cut or damaged") from error
    if len(data) > MAXIMUM_VOLUME_BYTES:
        raise ValueError("The volume is larger than the reader accepts")
    return data


def stored(record, pointer, count, what):
    """The stored bytes of one moment. The pointer counts from the start of the radial message."""
    if not pointer or not count:
        return b""
    if pointer < RADIAL_HEADER.size or pointer + count > RADIAL_MESSAGE_BYTES:
        raise ValueError(f"The {what} gates of a radial lie outside the data of its message")
    return record[MESSAGE_START + pointer:MESSAGE_START + pointer + count]


def read_radial(record):
    (milliseconds, days, unambiguous, azimuth, azimuth_number, status, elevation, elevation_number,
     surveillance_first, doppler_first, surveillance_gate, doppler_gate, surveillance_count, doppler_count,
     _sector, _calibration, reflectivity_at, velocity_at, width_at, resolution, pattern,
     _spare, _playback_1, _playback_2, _playback_3, nyquist, _attenuation, _threshold, _blanking,
     _rest) = RADIAL_HEADER.unpack_from(record, MESSAGE_START)
    return Radial(
        time=moment(days, milliseconds),
        azimuth=angle(azimuth),
        azimuth_number=azimuth_number,
        status=status,
        elevation=angle(elevation),
        elevation_number=elevation_number,
        unambiguous_range_km=unambiguous / 10.0,
        surveillance_first_gate_m=surveillance_first,
        surveillance_gate_m=surveillance_gate,
        doppler_first_gate_m=doppler_first,
        doppler_gate_m=doppler_gate,
        velocity_resolution=resolution,
        volume_coverage_pattern=pattern,
        nyquist_velocity=nyquist / 100.0,
        reflectivity=stored(record, reflectivity_at, surveillance_count, "reflectivity"),
        velocity=stored(record, velocity_at, doppler_count, "velocity"),
        spectrum_width=stored(record, width_at, doppler_count, "spectrum width"),
    )


def read_volume(raw):
    """Read a volume from the bytes of its file, gzip or not.

    Only whole records are read. A volume cut inside a record still gives its
    whole records, and `left_over_bytes` says how much followed them. Messages
    of other types are counted by type and not read. Whatever the reader
    cannot read is refused with a ValueError.
    """
    data = unpack(raw)
    if len(data) < HEADER_BYTES or data[:9] != b"ARCHIVE2." or not data[9:12].isdigit():
        raise ValueError("Not a Level II volume in the layout of 1999")
    days, milliseconds = struct.unpack_from(">II", data, 12)
    try:
        time = moment(days, milliseconds)
    except OverflowError as error:
        raise ValueError("The header of the volume holds no time the reader can give") from error
    records, left_over = divmod(len(data) - HEADER_BYTES, RECORD_BYTES)
    radials, other = [], {}
    for index in range(records):
        start = HEADER_BYTES + index * RECORD_BYTES
        record = data[start:start + RECORD_BYTES]
        kind = record[CHANNEL_HEADER_BYTES + 3]
        if kind == RADIAL_MESSAGE:
            radials.append(read_radial(record))
        else:
            other[kind] = other.get(kind, 0) + 1
    return Volume(
        name=data[:12].decode("ascii"),
        time=time,
        station=data[20:24],
        size=len(raw),
        sha256=hashlib.sha256(raw).hexdigest(),
        records=records,
        left_over_bytes=left_over,
        radials=tuple(radials),
        other_messages=other,
    )


def read_volume_file(path):
    """Read a volume from a file. No more of a file above the limit is read than shows that it is above it."""
    with open(path, "rb") as stream:
        return read_volume(stream.read(MAXIMUM_VOLUME_BYTES + 1))


def sweeps(volume):
    """The radials of each sweep, by elevation number, in the order the file holds them."""
    out = {}
    for radial in volume.radials:
        out.setdefault(radial.elevation_number, []).append(radial)
    return out


def velocity_ms(value, resolution):
    """Meters per second of one stored velocity byte.

    A stored 0 is a signal below threshold and a stored 1 is a range folded
    gate. Both give None. The value is as stored, so a velocity beyond the
    Nyquist velocity of its radial is still folded. The resolution code of the
    radial is 2 for steps of 0.5 and 4 for steps of 1. In the archived volumes
    of the design note a radial without velocity gates carries code 0, and
    that code is refused like any other.
    """
    if resolution not in VELOCITY_STEPS:
        raise ValueError(f"Unknown velocity resolution code {resolution}")
    if value in (BELOW_THRESHOLD, RANGE_FOLDED):
        return None
    return (value - 129) * VELOCITY_STEPS[resolution]


def reflectivity_dbz(value):
    """dBZ of one stored reflectivity byte, or None for a stored 0 or 1."""
    if value in (BELOW_THRESHOLD, RANGE_FOLDED):
        return None
    return (value - 2) / 2.0 - 32.0
