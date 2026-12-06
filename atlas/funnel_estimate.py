"""An estimated funnel surface for the periods that have a reported width.

The surface is the condensation isobar of a fitted vortex under cyclostrophic
balance, with the condensation level set so that the surface meets the ground
at the reported width. It is an estimate. It is never an observed shape, it
takes nothing from a rating and it is not a wind field. The derivation, the
assumptions and what each one costs are in docs/el-reno-funnel-estimate.md.
"""
from __future__ import annotations

import json
import math
import re
from datetime import date
from pathlib import Path

TOP_FIELDS = {"schema", "event", "kind", "surface", "sized_by", "placement", "profile", "top_metres", "sources",
              "tag", "statement", "assumption", "limits", "reviewed_on"}
PROFILE_FIELDS = {"form", "peak_speed_m_s", "peak_radius_m", "source_id", "locator"}
SOURCE_FIELDS = {"id", "citation", "url"}
GRAVITY = 9.80665
_ID = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
# Plain addresses only, so the build and the browser read them the same way.
_ADDRESS = re.compile(r"https://[a-z0-9](?:[a-z0-9.-]*[a-z0-9])?(?:/[A-Za-z0-9._~%+/-]*)?")
_UNREADABLE = re.compile("[\u0000-\u001f\u007f-\u009f\u200b-\u200f\u2028-\u202f\u2060\ud800-\udfff\ufeff]")


def _text(value):
    return (isinstance(value, str) and 1 <= len(value) <= 600 and re.search("[A-Za-z]", value) is not None
            and _UNREADABLE.search(value) is None and all(ord(character) < 0x10000 for character in value))


def _peak_constant():
    """The positive root of exp(b) = 1 + 2b, which puts the greatest speed at the stated radius."""
    low, high = 1.0, 2.0
    for _ in range(80):
        middle = (low + high) / 2
        if math.exp(middle) - 1 - 2 * middle > 0:
            high = middle
        else:
            low = middle
    return (low + high) / 2


PEAK_CONSTANT = _peak_constant()


def _pressure_shape(u):
    """(1 - exp(-u))^2 / u + 2 * integral of exp(-u s) / s for s from 1 to 2, by Simpson's rule."""
    if u == 0:
        return 2 * math.log(2)
    strips = 400
    total = sum((1 if i in (0, strips) else 4 if i % 2 else 2) * math.exp(-u * (1 + i / strips)) / (1 + i / strips)
                for i in range(strips + 1))
    return math.expm1(-u) ** 2 / u + 2 * total / strips / 3


def condensation_level(profile, width_metres):
    """The level in metres above the ground that makes the surface meet the ground at this width."""
    speed, radius = profile["peak_speed_m_s"], profile["peak_radius_m"]
    scale = speed ** 2 * PEAK_CONSTANT / (2 * math.expm1(-PEAK_CONSTANT) ** 2)
    return scale * _pressure_shape(PEAK_CONSTANT * (width_metres / 2) ** 2 / radius ** 2) / GRAVITY


def validate_funnel_estimate(data, event_id, reported_widths):
    """Check a funnel estimate record before the shared player may draw from it."""
    if (not isinstance(data, dict) or set(data) != TOP_FIELDS
            or type(data["schema"]) is not int or data["schema"] != 1 or data["event"] != event_id):
        raise ValueError("The funnel estimate belongs to a different event or schema")
    if (data["kind"] != "estimate" or data["surface"] != "condensation_isobar"
            or data["sized_by"] != "reported_widths_at_ground" or data["placement"] != "replay_center_position"):
        raise ValueError("A funnel estimate needs its kind, its surface, its sizing and its placement")
    widths = reported_widths.get("widths") if isinstance(reported_widths, dict) else None
    if not isinstance(widths, list) or not widths:
        raise ValueError("A funnel estimate needs the reported widths it is sized by")
    if not isinstance(data["sources"], list) or not 1 <= len(data["sources"]) <= 8:
        raise ValueError("A funnel estimate needs a bounded source list")
    sources = {}
    for source in data["sources"]:
        if not isinstance(source, dict) or set(source) != SOURCE_FIELDS:
            raise ValueError("Unsupported funnel estimate source fields")
        if not isinstance(source["id"], str) or not _ID.fullmatch(source["id"]) or source["id"] in sources:
            raise ValueError("Funnel estimate sources need distinct identities")
        if not _text(source["citation"]) or not isinstance(source["url"], str) or not _ADDRESS.fullmatch(source["url"]):
            raise ValueError("A funnel estimate source needs a citation and a plain HTTPS address")
        sources[source["id"]] = source
    profile = data["profile"]
    if not isinstance(profile, dict) or set(profile) != PROFILE_FIELDS or profile["form"] != "burgers_rott":
        raise ValueError("Unsupported funnel estimate profile")
    speed = profile["peak_speed_m_s"]
    if type(speed) not in (int, float) or not 10 <= speed <= 150 or round(speed * 10) / 10 != speed:
        raise ValueError("The profile needs its greatest speed in tenths of a metre per second")
    if type(profile["peak_radius_m"]) is not int or not 50 <= profile["peak_radius_m"] <= 5000:
        raise ValueError("The profile needs the radius of its greatest speed in whole metres")
    source = sources.get(profile["source_id"]) if isinstance(profile["source_id"], str) else None
    if source is None or not _text(profile["locator"]):
        raise ValueError("The profile names a source its record does not declare, or no place in it")
    if type(data["top_metres"]) is not int or not 50 <= data["top_metres"] <= 2000:
        raise ValueError("A funnel estimate needs the height of its top in whole metres")
    words = ("tag", "statement", "assumption", "limits")
    if not all(_text(data[key]) for key in words):
        raise ValueError("A funnel estimate needs its tag, statement, assumption and limits")
    # These are what the visitor reads, so they have to say estimate, name the
    # source and the assumption and carry the numbers the drawing uses.
    # The words are matched in plain ASCII, as the browser matches them.
    for key in ("tag", "statement"):
        if not re.search(r"\bestimate\b", data[key], re.I | re.A) or source["citation"] not in data[key]:
            raise ValueError("The tag and the statement must say estimate and name the source of the profile")
    if not all(re.search(r"\bassumed\b", data[key], re.I | re.A) for key in ("tag", "assumption")):
        raise ValueError("The tag and the assumption must say what is assumed")
    if f"{speed:g} m per second at about {profile['peak_radius_m']} m " not in data["statement"]:
        raise ValueError("The statement must give the speed and the radius of the profile")
    if f"drawn to {data['top_metres']} m above the ground" not in data["limits"]:
        raise ValueError("The limits must give the height the drawing stops at")
    for value in [*(data[key] for key in words), source["citation"], profile["locator"]]:
        if re.search("reconstruct", value, re.I | re.A):
            raise ValueError("An estimate is never called a reconstruction")
    try:
        reviewed = (isinstance(data["reviewed_on"], str)
                    and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", data["reviewed_on"]) is not None
                    and date.fromisoformat(data["reviewed_on"]).isoformat() == data["reviewed_on"])
    except ValueError:
        reviewed = False
    if not reviewed:
        raise ValueError("A funnel estimate needs its review date")
    # The drawing stops below the fitted condensation level of every width.
    for width in widths:
        if not data["top_metres"] < condensation_level(profile, width["metres"]):
            raise ValueError("The top of the drawing must lie below the fitted condensation level of every reported width")
    return data


def load_funnel_estimate(root: Path, event_id: str):
    """Read an event's funnel estimate, or None when it has no such record."""
    path = root / "exhibits" / event_id / "funnel-estimate.json"
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))
