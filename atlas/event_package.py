"""Versioned geographic replay and evidence-qualified appearance packages."""
from __future__ import annotations

import hashlib
import json
import math
import re
from datetime import date, datetime
from pathlib import Path
from urllib.parse import urlsplit

from .history import source_url
from .cameras import validate_camera_context
from .reported_widths import validate_reported_widths
from .funnel_estimate import validate_funnel_estimate
from .survey_anchors import RADAR_COVERAGE, RADAR_ROLE, SURVEY_COVERAGE, SURVEY_ROLES, _place, validate_survey_anchors

COVERAGE = {"positions": "published_minute_samples",
            "between_positions": "linear_longitude_latitude",
            "camera": "free_orbit", "appearance": "illustrative_symbol"}
TIMELINE_COVERAGE = {**COVERAGE, "appearance": "bounded_timeline"}


def fields(value, expected, label):
    if not isinstance(value, dict) or set(value) != set(expected):
        raise ValueError(f"Unexpected {label} fields; schema review required")


def asset_path(value, suffix):
    if not isinstance(value, str) or not re.fullmatch(r"(?:[a-z0-9][a-z0-9-]*/)*[a-z0-9][a-z0-9-]*\." + suffix, value):
        raise ValueError("Expected a relative public asset path")


def utc(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:Z|\+00:00)", value):
        raise ValueError("Expected normalized UTC time with whole seconds")
    stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if stamp.utcoffset() is None or stamp.utcoffset().total_seconds() != 0:
        raise ValueError("Expected explicit UTC time")
    return stamp


def _text(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Appearance {label} requires nonempty text")


def _number(value, label, minimum=None, maximum=None):
    try:
        finite = type(value) in (int, float) and math.isfinite(value)
    except OverflowError:
        finite = False
    if (not finite or
            (minimum is not None and value < minimum) or
            (maximum is not None and value > maximum)):
        raise ValueError(f"Invalid appearance {label}")


def _appearance_url(value):
    _text(value, "source locator")
    if any(character.isspace() or ord(character) < 32 for character in value) or "\\" in value:
        raise ValueError("Invalid appearance source locator")
    parsed = urlsplit(value)
    try:
        parsed.port
    except ValueError as error:
        raise ValueError("Invalid appearance source locator") from error
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("Appearance sources require public HTTPS without credentials")


def _validate_registration(registration, source, start, end):
    # This admits an explicit evidence record. It cannot authenticate inspection,
    # calibration or rights claims, and assigns no physical scale to form presets.
    fields(registration, ("source", "inspection", "timing", "camera", "rights", "uncertainty"), "appearance registration")
    identity = registration["source"]
    fields(identity, ("url", "video_id", "original_locator", "edit_identity", "sha256", "identity_basis"), "appearance source identity")
    for name in ("url", "original_locator"):
        _appearance_url(identity[name])
    for name in ("video_id", "edit_identity", "identity_basis"):
        _text(identity[name], name)
    if identity["url"] != source.get("url") or identity["video_id"] != source.get("video_id"):
        raise ValueError("Appearance edit identity differs from the selected footage source")
    digest = identity["sha256"]
    if digest is not None and (not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest)):
        raise ValueError("Invalid appearance media digest")
    inspection = registration["inspection"]
    fields(inspection, ("status", "start_video_seconds", "end_video_seconds", "reviewed_on", "discontinuities", "basis"), "appearance inspection")
    if inspection["status"] != "continuous_video_inspected":
        raise ValueError("Registered appearance requires continuous video inspection")
    if inspection["discontinuities"] != "none_observed":
        raise ValueError("Registered appearance cannot bridge a source discontinuity")
    _number(source.get("duration_seconds"), "source duration", 0)
    for name in ("start_video_seconds", "end_video_seconds"):
        _number(inspection[name], name, 0, source["duration_seconds"])
    if inspection["start_video_seconds"] >= inspection["end_video_seconds"]:
        raise ValueError("Appearance inspection requires a positive source interval")
    reviewed = inspection["reviewed_on"]
    if not isinstance(reviewed, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", reviewed):
        raise ValueError("Appearance review requires YYYY-MM-DD")
    date.fromisoformat(reviewed)
    _text(inspection["basis"], "inspection basis")
    timing = registration["timing"]
    fields(timing, ("method", "anchors", "uncertainty_seconds", "basis"), "appearance timing")
    if timing["method"] != "linear_verified":
        raise ValueError("Unsupported appearance time registration")
    _number(timing["uncertainty_seconds"], "time uncertainty", 0)
    if timing["uncertainty_seconds"] == 0:
        raise ValueError("Appearance clock uncertainty must remain explicit and positive")
    _text(timing["basis"], "timing basis")
    anchors = timing["anchors"]
    if not isinstance(anchors, list) or not 3 <= len(anchors) <= 128:
        raise ValueError("Appearance timing needs endpoints and an inspected interior anchor")
    stamps = []
    for index, anchor in enumerate(anchors):
        fields(anchor, ("video_seconds", "utc"), "appearance time anchor")
        _number(anchor["video_seconds"], "video anchor", inspection["start_video_seconds"], inspection["end_video_seconds"])
        stamp = utc(anchor["utc"])
        if index and (stamp <= stamps[-1] or anchor["video_seconds"] <= anchors[index - 1]["video_seconds"]):
            raise ValueError("Appearance time anchors must be strictly ordered")
        stamps.append(stamp)
    if stamps[0] != start or stamps[-1] != end:
        raise ValueError("Appearance time anchors do not bound the registered window")
    if (anchors[0]["video_seconds"] != inspection["start_video_seconds"] or
            anchors[-1]["video_seconds"] != inspection["end_video_seconds"]):
        raise ValueError("Appearance time anchors do not bound the inspected source interval")
    historical_span = (end - start).total_seconds()
    first_video, last_video = anchors[0]["video_seconds"], anchors[-1]["video_seconds"]
    for anchor, stamp in zip(anchors[1:-1], stamps[1:-1]):
        predicted = (anchor["video_seconds"] - first_video) * historical_span / (last_video - first_video)
        if abs((stamp - start).total_seconds() - predicted) > timing["uncertainty_seconds"] + 1e-9:
            raise ValueError("Appearance time anchors disagree with linear registration")
    camera = registration["camera"]
    fields(camera, ("mode", "coordinates", "bearing_degrees", "pitch_degrees", "roll_degrees", "position_uncertainty_m", "orientation_uncertainty_degrees", "lens_calibration", "basis"), "appearance camera")
    if camera["mode"] != "fixed_view":
        raise ValueError("Appearance schema supports a qualified fixed view only")
    coordinates = camera["coordinates"]
    if not isinstance(coordinates, list) or len(coordinates) != 2:
        raise ValueError("Appearance camera requires longitude and latitude")
    _number(coordinates[0], "camera longitude", -180, 180)
    _number(coordinates[1], "camera latitude", -90, 90)
    _number(camera["bearing_degrees"], "camera bearing", 0, 360)
    if camera["bearing_degrees"] == 360:
        raise ValueError("Appearance bearing must be below 360 degrees")
    _number(camera["pitch_degrees"], "camera pitch", -90, 90)
    _number(camera["roll_degrees"], "camera roll", -180, 180)
    _number(camera["position_uncertainty_m"], "position uncertainty", 0)
    _number(camera["orientation_uncertainty_degrees"], "orientation uncertainty", 0, 180)
    for name in ("lens_calibration", "basis"):
        _text(camera[name], "camera " + name)
    rights = registration["rights"]
    fields(rights, ("reuse", "creator", "uploader", "rights_holder", "basis"), "appearance rights")
    if rights["reuse"] != "external_links_only":
        raise ValueError("Appearance schema permits original source links only")
    for name in ("creator", "uploader", "rights_holder", "basis"):
        _text(rights[name], "rights " + name)
    if rights["creator"] != source.get("creator"):
        raise ValueError("Appearance creator differs from the selected footage source")
    _text(registration["uncertainty"], "registration uncertainty")
    return {(stamp - start).total_seconds() / historical_span: anchor["video_seconds"]
            for anchor, stamp in zip(anchors, stamps)}


def _photo_text(value, label, maximum=2000):
    if (not isinstance(value, str) or
            not value.replace("\ufeff", "").strip() or len(value) > maximum):
        raise ValueError(f"Invalid photographic {label}")


def _photo_id(value, label):
    if (not isinstance(value, str) or len(value) > 64 or
            not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", value)):
        raise ValueError(f"Invalid photographic {label}")


def _photo_url(value):
    _photo_text(value, "original URL", 2048)
    # Photo-only syntax supports explicit HTTPS, ASCII DNS (including punycode),
    # canonical decimal IPv4, decimal ports and whitespace/control-free suffixes.
    # IPv6 and raw Unicode hosts are outside this increment, not a trust judgment.
    # Preserve the URL identity; this checks neither DNS/publicness nor rights.
    if "\\" in value or any(character.isspace() or character == "\ufeff" or
                            ord(character) < 32 or 127 <= ord(character) <= 159
                            for character in value):
        raise ValueError("Invalid photographic original URL")
    match = re.fullmatch(
        r"https://([a-z0-9.-]+)(?::([0-9]{1,5}))?(?:[/?#][\s\S]*)?",
        value, flags=re.IGNORECASE | re.ASCII,
    )
    if match is None:
        raise ValueError("Photographic original URLs require explicit HTTPS without credentials")
    host, port = match.group(1), match.group(2)
    labels = host.split(".")
    dns = (all(re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?", label)
               for label in labels) and
           re.search(r"[A-Za-z]", labels[-1]) is not None)
    ipv4 = len(labels) == 4 and all(
        re.fullmatch(r"(?:0|[1-9][0-9]{0,2})", label) and int(label) <= 255
        for label in labels
    )
    if len(host) > 253 or not (dns or ipv4) or (port is not None and int(port) > 65535):
        raise ValueError("Photographic original URLs require ASCII DNS or canonical IPv4 with a valid port")


def _photo_digest(value):
    if value is not None and (not isinstance(value, str) or
                              not re.fullmatch(r"[0-9a-f]{64}", value)):
        raise ValueError("Invalid photographic digest")


def _photo_date(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        raise ValueError("Photographic inspection requires YYYY-MM-DD")
    date.fromisoformat(value)


def _validate_condensation_support(points):
    if not isinstance(points, list) or not 3 <= len(points) <= 64:
        raise ValueError('Condensation support requires three through 64 points')
    seen = set()
    for point in points:
        if not isinstance(point, list) or len(point) != 2:
            raise ValueError('Condensation support requires finite normalized pairs')
        for coordinate in point:
            _number(coordinate, 'condensation display coordinate', 0, 1)
        pair = tuple(point)
        if pair in seen:
            raise ValueError('Condensation support vertices must differ')
        seen.add(pair)
    def cross(a, b, c):
        return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    def on(a, b, p):
        return cross(a,b,p) == 0 and min(a[0],b[0]) <= p[0] <= max(a[0],b[0]) and min(a[1],b[1]) <= p[1] <= max(a[1],b[1])
    def intersects(a, b, c, d):
        ab_c, ab_d, cd_a, cd_b = cross(a,b,c), cross(a,b,d), cross(c,d,a), cross(c,d,b)
        return (((ab_c > 0 > ab_d or ab_c < 0 < ab_d) and (cd_a > 0 > cd_b or cd_a < 0 < cd_b)) or
                on(a,b,c) or on(a,b,d) or on(c,d,a) or on(c,d,b))
    area = 0
    for i, a in enumerate(points):
        b, prior = points[(i+1) % len(points)], points[(i-1) % len(points)]
        if math.hypot(b[0]-a[0],b[1]-a[1]) < 1e-6:
            raise ValueError('Condensation support segment is below display precision')
        if cross(prior,a,b) == 0 and (a[0]-prior[0])*(b[0]-a[0])+(a[1]-prior[1])*(b[1]-a[1]) < 0:
            raise ValueError('Condensation support cannot double back')
        area += a[0]*b[1]-b[0]*a[1]
        for j in range(i+1, len(points)):
            if j == i+1 or i == 0 and j == len(points)-1:
                continue
            if intersects(a,b,points[j],points[(j+1) % len(points)]):
                raise ValueError('Condensation support cannot self-intersect')
    if abs(area) < 1e-6:
        raise ValueError('Condensation support needs nonzero display area')


def _validate_partial_form(form, version):
    if form is None:
        return
    condensation = version in (4, 5) and isinstance(form, dict) and form.get("kind") == "visible_condensation_region"
    fields(form, ("kind", "authorship", "coordinate_space", "component", "points",
                  "basis", "use_basis", "limits") + (("closure", "completeness") if condensation else ()),
           "partial photographic form")
    if (not (form["kind"] == "visible_margin" or condensation) or form["authorship"] != "independently_authored" or
            form["coordinate_space"] != "normalized_schematic_plane"):
        raise ValueError("Unsupported partial photographic form")
    _photo_text(form["component"], "partial component", 512)
    for name in ("basis", "use_basis"):
        _photo_text(form[name], "partial " + name)
    limits = form["limits"]
    if not isinstance(limits, list) or not 1 <= len(limits) <= 16:
        raise ValueError("Partial photographic form requires bounded limits")
    for text in limits:
        _photo_text(text, "partial limit", 1000)
    if condensation:
        if form["closure"] != "display_support_only" or form["completeness"] != "partial":
            raise ValueError("Condensation closure is display support only; optical completeness remains partial")
        _validate_condensation_support(form["points"])
        return
    points = form["points"]
    if not isinstance(points, list) or not 2 <= len(points) <= 64:
        raise ValueError("Partial photographic form requires two through 64 points")
    for index, point in enumerate(points):
        if not isinstance(point, list) or len(point) != 2:
            raise ValueError("Partial photographic points require coordinate pairs")
        for coordinate in point:
            _number(coordinate, "partial coordinate", 0, 1)
        if index and point == points[index - 1]:
            raise ValueError("Partial photographic margin cannot collapse a segment")
    if points[0] == points[-1]:
        raise ValueError("Partial photographic margin must remain open")


def _validate_source_comparison(value, reported):
    """Declared documentary context only; no shared exposure or clock accuracy."""
    fields(value, ("id", "kind", "source_id", "record_id", "url", "video_id",
                   "version_identity", "duration_seconds", "requested_seconds",
                   "callback_seconds", "paused_seconds", "printed_clock", "printed_utc",
                   "reading_precision", "visibility_limits", "scene_features",
                   "exposure_identity", "reviewed_on", "inspection_basis", "reuse",
                   "rights_basis", "limits", "contract_sha256"), "source comparison")
    for name in ("id", "source_id", "record_id"):
        _photo_id(value[name], name)
    if (value["kind"] != "source_label_and_scene_context"
            or value["exposure_identity"] != "unknown"
            or value["reuse"] != "external_links_only"):
        raise ValueError("Source comparison requires context, unknown exposure and original links")
    if (not isinstance(value["video_id"], str)
            or not re.fullmatch(r"[A-Za-z0-9_-]{11}", value["video_id"])
            or value["url"] != "https://www.youtube.com/watch?v=" + value["video_id"]):
        raise ValueError("Source comparison watch identity differs")
    _number(value["duration_seconds"], "comparison duration", 0.001, 72000)
    for name in ("requested_seconds", "callback_seconds", "paused_seconds"):
        _number(value[name], name, 0, value["duration_seconds"])
    precision = value["reading_precision"]
    suffix = r"\.\d{3}Z" if precision == "millisecond_label_readable" else "Z"
    if precision not in ("millisecond_label_readable", "whole_second_label_readable"):
        raise ValueError("Unsupported comparison clock reading precision")
    label = value["printed_utc"]
    if (not isinstance(label, str)
            or not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}" + suffix, label)
            or value["printed_clock"] != label[11:-1]):
        raise ValueError("Invalid literal comparison clock label")
    stamp = datetime.fromisoformat(label.replace("Z", "+00:00"))
    if not 0 <= (stamp - reported).total_seconds() < 1:
        raise ValueError("Comparison clock differs from the reported photo second")
    for name in ("version_identity", "visibility_limits", "inspection_basis", "rights_basis"):
        _photo_text(value[name], name)
    _photo_date(value["reviewed_on"])
    if not isinstance(value["contract_sha256"], str) or not re.fullmatch(r"[a-f0-9]{64}", value["contract_sha256"]):
        raise ValueError("Source comparison lacks its declared contract identity")
    for name in ("scene_features", "limits"):
        if not isinstance(value[name], list) or not 1 <= len(value[name]) <= 8:
            raise ValueError("Source comparison requires bounded features and limits")
        for text in value[name]:
            _photo_text(text, name, 1000)


def _validate_hosted_photo(value, sample):
    """An item reference, not a source-wide hosting grant or registration."""
    fields(value, ("record_id", "source_id", "original_url", "asset", "sha256", "bytes",
                   "width", "height", "alt", "caption", "creator", "rights_basis", "creator_report"),
           "hosted documentary photograph")
    for key in ("record_id", "source_id"):
        _photo_id(value[key], key)
    _photo_url(value["original_url"])
    _photo_digest(value["sha256"])
    if (value["sha256"] is None or value["sha256"] == sample["image"]["sha256"]
            or value["asset"] != "assets/el-reno-2013/" + sample["id"] + "-full.jpg"
            or type(value["bytes"]) is not int or not 1 <= value["bytes"] <= 2 * 1024 * 1024
            or any(type(value[k]) is not int or not 1 <= value[k] <= 16384 for k in ("width", "height"))):
        raise ValueError("Hosted full photograph needs its own bounded file identity")
    for key in ("alt", "caption", "creator", "rights_basis"):
        _photo_text(value[key], key, 2000)
    report = value["creator_report"]
    fields(report, ("kind", "lineage", "viewpoint", "movie_url", "movie_locator", "movie_seconds",
                    "limits", "clock_disposition"), "creator documentary report")
    if report["kind"] != "creator_reported_documentary_context":
        raise ValueError("Creator testimony is documentary context only")
    for key in ("lineage", "viewpoint", "limits", "clock_disposition"):
        _photo_text(report[key], key, 3000)
    _photo_url(report["movie_url"])
    label = report["movie_locator"]
    if (not isinstance(label, str) or not re.fullmatch(r"[0-9]{1,3}:[0-5][0-9]", label)
            or type(report["movie_seconds"]) is not int
            or report["movie_seconds"] != int(label.split(":")[0]) * 60 + int(label.split(":")[1])):
        raise ValueError("Creator movie locator differs from its navigation label")


def _validate_photos(timeline, start, end):
    # These checks establish declared consistency, not authentic inspection,
    # source identity, clock accuracy or permission to reuse source pixels.
    rows = timeline["photo_sources"]
    sequences = timeline["photo_sequences"]
    if not isinstance(rows, list) or len(rows) > 16:
        raise ValueError("Photographic timelines permit at most 16 resource sources")
    if not isinstance(sequences, list) or len(sequences) > 16:
        raise ValueError("Photographic timelines permit at most 16 sparse sequences")
    sources, resource_identities = {}, set()
    for source in rows:
        fields(source, ("id", "url", "title", "creator", "publisher",
                        "publication_identity", "version_identity", "original_locator",
                        "sha256", "identity_basis", "rights"), "photographic source")
        _photo_id(source["id"], "source identity")
        if source["id"] in sources:
            raise ValueError("Duplicate photographic source identity")
        _photo_url(source["url"])
        for name in ("title", "creator", "publisher", "publication_identity",
                     "version_identity", "original_locator"):
            _photo_text(source[name], name, 512)
        _photo_digest(source["sha256"])
        _photo_text(source["identity_basis"], "source identity basis")
        identity = tuple(source[name] for name in
                         ("url", "publication_identity", "version_identity", "original_locator"))
        if identity in resource_identities:
            raise ValueError("Duplicate photographic resource version")
        resource_identities.add(identity)
        rights = source["rights"]
        fields(rights, ("reuse", "rights_holder", "basis"), "photographic rights")
        if rights["reuse"] != "external_links_only":
            raise ValueError("Photographic sources permit original external links only")
        _photo_text(rights["rights_holder"], "rights holder", 512)
        _photo_text(rights["basis"], "rights basis")
        sources[source["id"]] = source

    sequence_ids, sample_ids, exposures, image_locators = set(), set(), set(), set()
    comparison_ids = set()
    total = 0
    for sequence in sequences:
        fields(sequence, ("id", "basis", "samples"), "photographic sequence")
        _photo_id(sequence["id"], "sequence identity")
        if sequence["id"] in sequence_ids:
            raise ValueError("Duplicate photographic sequence identity")
        sequence_ids.add(sequence["id"])
        _photo_text(sequence["basis"], "sequence basis")
        samples = sequence["samples"]
        if not isinstance(samples, list) or not 1 <= len(samples) <= 64:
            raise ValueError("Photographic sequences need one through 64 samples")
        total += len(samples)
        if total > 256:
            raise ValueError("Photographic timelines permit at most 256 samples")
        previous = None
        for sample in samples:
            fields(sample, ("id", "source_id", "exposure_id", "image", "reported_utc",
                            "timing", "inspection", "viewpoint", "characteristics",
                            "boundary_limits", "shape", "extent") +
                   (("partial_form",) if timeline["schema_version"] in (3, 4, 5) else ()) +
                   (("source_comparison",) if timeline["schema_version"] in (4, 5) and isinstance(sample, dict) and "source_comparison" in sample else ()) +
                   (("hosted_image",) if timeline["schema_version"] == 5 and isinstance(sample, dict) and "hosted_image" in sample else ()),
                   "photographic sample")
            _photo_id(sample["id"], "sample identity")
            _photo_id(sample["source_id"], "sample source identity")
            _photo_id(sample["exposure_id"], "exposure identity")
            if sample["id"] in sample_ids:
                raise ValueError("Duplicate photographic sample identity")
            if sample["source_id"] not in sources:
                raise ValueError("Photographic sample lacks its original resource source")
            if sample["exposure_id"] in exposures:
                raise ValueError("Duplicate photographic exposure; crops are not new exposures")
            sample_ids.add(sample["id"])
            exposures.add(sample["exposure_id"])
            image = sample["image"]
            fields(image, ("original_url", "panel_locator", "sha256", "identity_basis"),
                   "photographic image identity")
            _photo_url(image["original_url"])
            _photo_text(image["panel_locator"], "original image or panel locator", 512)
            _photo_digest(image["sha256"])
            _photo_text(image["identity_basis"], "image identity basis")
            locator = (sample["source_id"], image["original_url"], image["panel_locator"])
            if locator in image_locators:
                raise ValueError("Duplicate photographic image or panel locator")
            image_locators.add(locator)
            stamp = utc(sample["reported_utc"])
            if not start <= stamp <= end or (previous is not None and stamp <= previous):
                raise ValueError("Photographic samples must be strictly ordered within replay coverage")
            previous = stamp
            if "source_comparison" in sample:
                comparison = sample["source_comparison"]
                _validate_source_comparison(comparison, stamp)
                if comparison["id"] in comparison_ids:
                    raise ValueError("Duplicate source comparison identity")
                comparison_ids.add(comparison["id"])
            if "hosted_image" in sample:
                _validate_hosted_photo(sample["hosted_image"], sample)
            timing = sample["timing"]
            fields(timing, ("method", "basis", "uncertainty_seconds", "uncertainty_basis"),
                   "photographic timing")
            if timing["method"] != "source_reported":
                raise ValueError("Unsupported photographic timing method")
            _photo_text(timing["basis"], "reported timing basis")
            _photo_text(timing["uncertainty_basis"], "sourced timing uncertainty basis")
            if timing["uncertainty_seconds"] is not None:
                _number(timing["uncertainty_seconds"], "photographic timing uncertainty", 0)
            inspection = sample["inspection"]
            fields(inspection, ("status", "pixels", "reviewed_on", "basis"),
                   "photographic inspection")
            if inspection["status"] != "still_pixels_inspected":
                raise ValueError("Photographic samples require a still-pixel inspection declaration")
            _photo_text(inspection["pixels"], "inspected pixels")
            _photo_date(inspection["reviewed_on"])
            _photo_text(inspection["basis"], "inspection basis")
            viewpoint = sample["viewpoint"]
            numeric_fields = ("coordinates", "bearing_degrees", "pitch_degrees", "roll_degrees",
                              "position_uncertainty_m", "orientation_uncertainty_degrees",
                              "lens_calibration")
            fields(viewpoint, ("mode", "description", "basis") + numeric_fields,
                   "photographic viewpoint")
            if viewpoint["mode"] != "qualitative_text":
                raise ValueError("Photographic viewpoints require sourced qualitative text")
            _photo_text(viewpoint["description"], "viewpoint description")
            _photo_text(viewpoint["basis"], "viewpoint basis")
            if any(viewpoint[name] is not None for name in numeric_fields):
                raise ValueError("Qualitative photographic registration cannot invent numeric camera fields")
            for name in ("characteristics", "boundary_limits"):
                texts = sample[name]
                if not isinstance(texts, list) or not 1 <= len(texts) <= 16:
                    raise ValueError(f"Photographic {name} needs one through 16 descriptions")
                for text in texts:
                    _photo_text(text, name, 1000)
            if sample["shape"] is not None or sample["extent"] is not None:
                raise ValueError("Qualitative photographic geometry must remain explicitly null")
            if timeline["schema_version"] in (3, 4, 5):
                _validate_partial_form(sample["partial_form"], timeline["schema_version"])


def validate_appearance_timeline(timeline, event_id, start, end, footage_sources):
    """Check legacy windows and separately declared sparse photographic samples."""
    version = timeline.get("schema_version") if isinstance(timeline, dict) else None
    is_photographic = type(version) in (int, float) and version in (2, 3, 4, 5)
    extra = ("photo_sources", "photo_sequences") if is_photographic else ()
    fields(timeline, ("schema_version", "event", "windows") + extra, "appearance timeline")
    if not ((type(version) is int and version == 1) or is_photographic) or timeline["event"] != event_id:
        raise ValueError("Appearance timeline identity or schema differs")
    windows = timeline["windows"]
    if not isinstance(windows, list) or len(windows) > 16:
        raise ValueError("Appearance timeline requires at most 16 bounded windows")
    if not isinstance(footage_sources, list) or not (1 if version == 1 else 0) <= len(footage_sources) <= 8:
        raise ValueError("Appearance timeline requires reviewed footage source identities")
    sources = {}
    for source in footage_sources:
        if (not isinstance(source, dict) or not isinstance(source.get("id"), str) or
                not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", source["id"]) or source["id"] in sources):
            raise ValueError("Invalid or duplicate appearance footage source identity")
        sources[source["id"]] = source
    ids, lane_ends = set(), {}
    previous_start = None
    for window in windows:
        fields(window, ("id", "start_utc", "end_utc", "source_id", "kind", "basis", "registration", "keys"), "appearance window")
        identifier = window["id"]
        if not isinstance(identifier, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", identifier) or identifier in ids:
            raise ValueError("Invalid or duplicate appearance window identity")
        ids.add(identifier)
        window_start, window_end = utc(window["start_utc"]), utc(window["end_utc"])
        if not start <= window_start < window_end <= end or (previous_start is not None and window_start < previous_start):
            raise ValueError("Appearance windows must be ordered within replay coverage")
        previous_start = window_start
        _text(window["basis"], "window basis")
        source_id = window["source_id"]
        registered_keys = None
        if window["kind"] == "illustrative":
            if source_id is not None or window["registration"] is not None:
                raise ValueError("Illustrative appearance cannot claim source registration")
        elif window["kind"] == "registered":
            if not isinstance(source_id, str) or source_id not in sources:
                raise ValueError("Registered appearance requires a matching footage source")
            registered_keys = _validate_registration(window["registration"], sources[source_id], window_start, window_end)
        else:
            raise ValueError("Unsupported appearance window kind")
        if source_id in lane_ends and window_start <= lane_ends[source_id]:
            raise ValueError("Appearance windows overlap within the same source")
        lane_ends[source_id] = window_end
        keys = window["keys"]
        if not isinstance(keys, list) or not 2 <= len(keys) <= 64:
            raise ValueError("Appearance window requires two through 64 form keys")
        for index, key in enumerate(keys):
            fields(key, ("at", "shape", "extent", "label"), "appearance form key")
            _number(key["at"], "form key position", 0, 1)
            _number(key["extent"], "condensation extent", 0, 1)
            if not isinstance(key["shape"], str) or key["shape"] not in {"cone", "wedge", "rope"}:
                raise ValueError("Unsupported normalized appearance form")
            _text(key["label"], "form observation")
            if index and key["at"] <= keys[index - 1]["at"]:
                raise ValueError("Appearance form keys must be strictly ordered")
        if keys[0]["at"] != 0 or keys[-1]["at"] != 1:
            raise ValueError("Appearance form keys must cover their own window")
        if registered_keys is not None and any(key["at"] not in registered_keys for key in keys):
            raise ValueError("Observed appearance form keys require an exact inspected timing anchor")
    if is_photographic:
        _validate_photos(timeline, start, end)
    return timeline


def validate_index(index):
    fields(index, ("schema_version", "default_event", "events"), "event index")
    if type(index["schema_version"]) is not int or index["schema_version"] not in (1, 2):
        raise ValueError("Unsupported event index version")
    if not isinstance(index["events"], list) or not index["events"]:
        raise ValueError("An event index needs entries")
    seen, published = set(), set()
    for event in index["events"]:
        fields(event, ("id", "title", "documentary", "replay") + (("chronology",) if index["schema_version"] == 2 else ()), "event")
        if not isinstance(event["id"], str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", event["id"]) or event["id"] in seen:
            raise ValueError("Invalid or duplicate event identity")
        if not isinstance(event["title"], str) or not event["title"].strip():
            raise ValueError("Event title required")
        asset_path(event["documentary"], "html")
        if event["replay"] is not None:
            if event["replay"] != f"events/{event['id']}.json":
                raise ValueError("Replay path must identify its event")
        if event.get("chronology") is not None and event["chronology"] != f"events/{event['id']}-chronology.json":
            raise ValueError("Chronology path must identify its event")
        if event.get("chronology") is not None and event["replay"] is not None:
            raise ValueError("Combined chronology and replay synchronization is not supported yet")
        for path in (event['replay'], event.get('chronology')):
            if path is not None:
                if path in published:
                    raise ValueError('Event metadata publication paths must be distinct')
                published.add(path)
        seen.add(event["id"])
    if index["default_event"] not in seen:
        raise ValueError("Default event is absent")


def _feature_shape(feature):
    """The kind of a feature and its coordinates, or a refusal when it has another shape.

    The browser makes the same check in `web/event-package-model.mjs`. What
    a role and its fields mean is checked afterwards.
    """
    geometry = feature.get("geometry") if isinstance(feature, dict) else None
    if not isinstance(geometry, dict) or not isinstance(feature.get("properties"), dict):
        raise ValueError("A geographic feature needs a geometry and properties")
    kind, coordinates = geometry.get("type"), geometry.get("coordinates")
    if kind not in ("Point", "LineString", "Polygon"):
        raise ValueError("Unsupported geographic feature role")
    places = [coordinates] if kind == "Point" else coordinates
    if kind == "Polygon" and isinstance(coordinates, list):
        places = [place for ring in coordinates for place in (ring if isinstance(ring, list) else [None])]
    if not isinstance(places, list) or not all(_place(place) for place in places):
        raise ValueError("Invalid geographic coordinates")
    return kind, coordinates


def validate_replay(config, bundle):
    # Version 3 places times a survey printed, and version 4 adds radar points beside them.
    # Versions 1 and 2 keep their fields and their rules.
    version = config.get("schema_version") if isinstance(config, dict) else None
    if type(version) is not int:
        raise ValueError("The replay version must be written as a whole number")
    survey, radar = version in (3, 4), version == 4
    fields(config, ("schema_version", "event_id", "bundle", "clock", "geography_source", "coverage")
           + (("placement_sources",) if survey else ()) + (("radar_sources",) if radar else ()), "replay")
    if version not in (1, 2, 3, 4):
        raise ValueError("Unsupported replay version")
    if config["event_id"] != bundle["exhibit"]["id"]:
        raise ValueError("Replay and exhibit identities differ")
    asset_path(config["bundle"], "json")
    coverage = {1: COVERAGE, 2: TIMELINE_COVERAGE, 3: SURVEY_COVERAGE, 4: RADAR_COVERAGE}[config["schema_version"]]
    if config["coverage"] != coverage:
        raise ValueError("Unsupported coverage; historical appearance needs a reviewed schema")
    if config["schema_version"] == 1 and "appearance_timeline" in bundle:
        raise ValueError("Appearance timeline requires replay schema version 2")
    clock = config["clock"]
    fields(clock, ("start_utc", "end_utc", "time_zone", "precision", "basis"), "clock")
    for bound in ("start_utc", "end_utc"):
        # Match the browser contract before a valid Python-only spelling is
        # published as a replay that the shared loader cannot open.
        value = clock[bound]
        if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:00(?:Z|\+00:00)", value):
            raise ValueError("Clock bounds require minute UTC format YYYY-MM-DDTHH:MM:00Z or +00:00")
    start, end = utc(clock["start_utc"]), utc(clock["end_utc"])
    if start >= end or clock["precision"] != "minute" or not isinstance(clock["basis"], str) or not clock["basis"].strip():
        raise ValueError("Invalid clock interval or evidence basis")
    # Windows stdlib Python may have no IANA database. Check identifier syntax
    # here; the browser/Node loader verifies it through Intl before playback.
    if not isinstance(clock["time_zone"], str) or not re.fullmatch(r"[A-Za-z_]+(?:/[A-Za-z_+-]+)*", clock["time_zone"]):
        raise ValueError("Invalid display time zone identifier")
    source = config["geography_source"]
    fields(source, ("url", "sha256"), "geography source")
    source_url(source["url"])
    if not isinstance(source["sha256"], str) or not re.fullmatch(r"[0-9a-f]{64}", source["sha256"]):
        raise ValueError("Invalid geography source digest")
    geography = bundle.get("geometry")
    if not isinstance(geography, dict) or not isinstance(geography.get("source"), dict) or not isinstance(geography.get("features"), list):
        raise ValueError("Replay geography needs its source and a list of features")
    if any(geography["source"].get(key) != value for key, value in source.items()):
        raise ValueError("Geography source differs from reviewed package")
    kinds = {kind: [] for kind in ("Point", "LineString", "Polygon")}
    roles = SURVEY_ROLES if survey else {"Point": "published_center_position", "LineString": "published_center_path", "Polygon": "published_tornado_outline"}
    shapes = [_feature_shape(feature) for feature in geography["features"]]
    for feature, (kind, coordinates) in zip(geography["features"], shapes):
        if radar and kind == "Point" and feature["properties"].get("role") == RADAR_ROLE:
            # A radar point is no pin and comes from no file of the geography. The survey checks hold it to its sweep.
            continue
        if feature["properties"].get("role") != roles[kind]:
            raise ValueError("Unsupported geographic feature role")
        if feature["properties"].get("source_sha256") != source["sha256"] or feature["properties"].get("source_url") != source["url"]:
            raise ValueError("Geographic feature provenance differs")
        if kind == "LineString" and len(coordinates) < 2:
            raise ValueError("Replay path needs at least two coordinates")
        if kind == "Polygon" and (len(coordinates) != 1 or len(coordinates[0]) < 4 or coordinates[0][0] != coordinates[0][-1]):
            raise ValueError("Replay outline must retain closed source rings")
        kinds[kind].append(feature)
    if len(kinds["Point"]) < 2 or len(kinds["LineString"]) != 1 or len(kinds["Polygon"]) != 1:
        raise ValueError("Replay requires timed points, one path and one outline")
    stamps = [utc(point["properties"].get("utc")) for point in kinds["Point"]]
    if any(not isinstance(point["properties"].get("display_time"), str) or not point["properties"]["display_time"].strip() for point in kinds["Point"]):
        raise ValueError("An anchor position needs a plain display label" if survey else "Source positions need their reviewed display labels")
    if stamps[0] != start or stamps[-1] != end or any(a >= b for a, b in zip(stamps, stamps[1:])):
        raise ValueError("The clock does not match the ordered anchor positions" if survey else "Clock does not match ordered source positions")
    if any(stamp.second or stamp.microsecond for stamp in stamps):
        raise ValueError("Survey anchor times need whole minute UTC" if survey else "Minute coverage cannot imply subminute observations")
    for key in ("timeline_media", "footage"):
        if bundle[key]["event"] != config["event_id"]:
            raise ValueError("Evidence belongs to a different event")
    if bundle.get("cameras") is not None:
        validate_camera_context(bundle["cameras"], config["event_id"])
    footage_ids = {source['id'] for source in bundle['footage']['sources']}
    for anchor in bundle["footage"]["anchors"]:
        if anchor["source_id"] not in footage_ids:
            raise ValueError("Footage anchor does not identify the supported source")
        if not start <= utc(anchor["utc"]) <= end:
            raise ValueError("Footage anchor outside geographic coverage")
    if survey:
        validate_survey_anchors(config, bundle, start, end)
        return
    if config["schema_version"] == 2:
        validate_appearance_timeline(bundle.get("appearance_timeline"), config["event_id"], start, end,
                                     bundle["footage"]["sources"])
    if bundle.get("reported_widths") is not None:
        validate_reported_widths(bundle["reported_widths"], config["event_id"], start, end)
    # An estimate is sized by the reported widths, so it cannot stand without them.
    if bundle.get("funnel_estimate") is not None:
        validate_funnel_estimate(bundle["funnel_estimate"], config["event_id"], bundle.get("reported_widths"))


def reviewed_index(root: Path):
    index = json.loads((root / "exhibits/events.json").read_text(encoding="utf-8"))
    validate_index(index)
    return index


def selected_events(index, event_ids):
    if event_ids is None:
        return index['events']
    if not event_ids or len(set(event_ids)) != len(event_ids):
        raise ValueError('Select distinct reviewed event identities')
    if set(event_ids) - {row['id'] for row in index['events']}:
        raise ValueError('Event is absent from the reviewed index')
    return [row for row in index['events'] if row['id'] in event_ids]


def replay_inputs(root: Path, event_ids=None, *, overrides=None):
    """Read reviewed replay inputs without requiring documentary events to invent one."""
    events = selected_events(reviewed_index(root), event_ids)
    overrides = overrides or {}
    if set(overrides) - {event['id'] for event in events if event['replay'] is not None}:
        raise ValueError('Replay override is not a selected reviewed replay')
    result = {}
    for event in events:
        if event['replay'] is not None:
            if event['id'] in overrides:
                result[event['id']] = overrides[event['id']]
                continue
            config = json.loads((root / 'exhibits' / event['id'] / 'replay.json').read_text(encoding='utf-8'))
            asset_path(config['bundle'], 'json')
            result[event['id']] = (config['bundle'], (root / 'web' / config['bundle']).read_bytes())
    return result


def build_event_packages(root: Path, bundles, *, event_ids=None):
    """Validate all selected inputs before returning a publication packet.

    Bundles map reviewed event identities to (public path, exact UTF-8 bytes).
    A selected documentary chronology has no replay input. Partial publication
    omits the index so it cannot advertise packages absent from that packet.
    """
    index = reviewed_index(root)
    events = selected_events(index, event_ids)
    if any(not (root / 'web' / entry['documentary']).is_file() for entry in events):
        raise ValueError('Selected documentary page is missing')
    required = {event['id'] for event in events if event['replay'] is not None}
    if not isinstance(bundles, dict) or set(bundles) != required:
        raise ValueError('Replay inputs must exactly match the selected reviewed events')
    reserved = {'events.json'} | {row['replay'] for row in index['events'] if row['replay']}
    reserved |= {row['chronology'] for row in index['events'] if row.get('chronology')}
    configs = {}
    declared_paths = set()
    for row in index['events']:
        if row['replay'] is not None and required:
            config = json.loads((root / 'exhibits' / row['id'] / 'replay.json').read_text(encoding='utf-8'))
            if config.get('event_id') != row['id']:
                raise ValueError('Replay configuration differs from its reviewed event identity')
            asset_path(config['bundle'], 'json')
            if config['bundle'] in reserved or config['bundle'] in declared_paths:
                raise ValueError('Replay bundle path collides with another publication asset')
            declared_paths.add(config['bundle'])
            configs[row['id']] = config
    artifacts = {'events.json': index} if event_ids is None else {}
    bundle_paths = set()
    from .chronology import validate_chronology
    for event in events:
        if event['replay'] is not None:
            name, raw = bundles[event['id']]
            asset_path(name, 'json')
            if name in reserved or name in bundle_paths:
                raise ValueError('Replay bundle path collides with another publication asset')
            if not isinstance(raw, bytes):
                raise ValueError('Replay publication requires exact bundle bytes')
            config = configs[event['id']]
            validate_replay(config, json.loads(raw.decode('utf-8')))
            if config['bundle'] != name:
                raise ValueError('Replay bundle path differs from generated destination')
            bundle_paths.add(name)
            artifacts[name] = raw
            artifacts[event['replay']] = {**config, 'bundle_sha256': hashlib.sha256(raw).hexdigest()}
        if event.get('chronology'):
            data = json.loads((root / 'exhibits' / event['id'] / 'chronology.json').read_text(encoding='utf-8'))
            artifacts[event['chronology']] = validate_chronology(data, event['id'], root)
    return artifacts


def publication_artifacts(root: Path, bundle_bytes: bytes, bundle_name="data.json"):
    """Compatibility entry point for the existing source converter."""
    event_id = json.loads(bundle_bytes)['exhibit']['id']
    if not any(row['id'] == event_id and row['replay'] is not None for row in reviewed_index(root)['events']):
        raise ValueError('Exhibit is not registered for geographic replay')
    inputs = replay_inputs(root, overrides={event_id: (bundle_name, bundle_bytes)})
    return {path: data for path, data in build_event_packages(root, inputs).items()
            if not isinstance(data, bytes)}


def same_json(left, right):
    """Compare JSON values without Python's boolean/number equality coercion."""
    def canonical(value):
        return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False)
    try:
        return canonical(left) == canonical(right)
    except (ValueError, TypeError):
        return False


def check_event_packages(root: Path):
    for relative, expected in build_event_packages(root, replay_inputs(root)).items():
        actual = (root / 'web' / relative).read_bytes()
        matches = actual == expected if isinstance(expected, bytes) else same_json(json.loads(actual), expected)
        if not matches:
            raise ValueError(f'Stale event package: {relative}')


def write_packages(web: Path, artifacts):
    for relative, data in artifacts.items():
        path = web / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        raw = data if isinstance(data, bytes) else (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        if not isinstance(data, bytes) and path.is_file():
            try:
                if same_json(json.loads(path.read_bytes()), data):
                    continue
            except (ValueError, UnicodeError):
                pass
        path.write_bytes(raw)


def main():
    import argparse
    parser = argparse.ArgumentParser(description='Publish packages from the reviewed event index')
    parser.add_argument('--event', action='append', help='Publish only this reviewed event, without replacing the index')
    parser.add_argument('--output', type=Path, help='Output directory, defaulting to the museum web directory')
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    artifacts = build_event_packages(root, replay_inputs(root, args.event), event_ids=args.event)
    write_packages(args.output or root / 'web', artifacts)
    print(json.dumps({'published': sorted(artifacts)}, indent=2))


if __name__ == '__main__':
    main()
