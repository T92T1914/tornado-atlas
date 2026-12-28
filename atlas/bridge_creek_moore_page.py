"""Publish the Bridge Creek and Moore bundle and the page that lists its rows.

The page is written from the bundle and from the sentences of
`exhibits/bridge-creek-moore-1999/page.json`. Every row, every note and every
digest on it comes from the bundle or the manifest, so the page prints no row
and no note the package does not hold. The sentences of the seed take their
times, counts and lengths from the bundle and the manifest. The rating and the count of killed
in the opening are words of the seed, which names the page that gives them.
The section on the radar volumes lists every volume the package read with its
result. A placed sweep prints the numbers of its radar point, and any other
sweep prints why it has none, worked out from its own entry and the limits of
the method. The page prints no velocity of a sweep.
The county segments are the chapters of the replay, with the counts Storm Data
prints for each and their sums.
The page needs no script to be read.
"""
from __future__ import annotations

import json
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import urlencode

from .bridge_creek_moore import EVENT, FOLDER, build, display_time
from .museum_navigation import navigation
from .museum_reading import element, link, text

PLACEMENT_WORDS = {
    "outline_tip": "End of the published outline",
    "line_crossing": "Line crossing",
    "edge_contact": "Edge contact",
    "junction_point": "Road junction",
    "stretch": "Stretch of the midline, not pinned",
}
BASIS_WORDS = {"estimate": "Estimate"}
NOTE_KINDS = ("source_conflict", "source_statement")
RADAR_ROLE = "radar_couplet_center"
RESULT_WORDS = {"placed": "Placed", "in_doubt": "In doubt", "not_placed": "Not placed"}
# One rule changed in each further placing of a sweep above the floor, in the words of the page.
VARIANT_WORDS = {
    "diagonals_joined": "With the diagonals joined",
    "no_mending": "Without the mending",
    "pair_limit": "With the limit of {doubt_pair_limit_km} km between the two gates",
}
MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December")


def kilometres(metres):
    return f"{metres / 1000:.2f}"


def closed(words):
    """words as a sentence, with one period at its end. A quotation that ends on a period keeps it."""
    return words if words.rstrip('"').endswith(".") else words + "."


def bundle_bytes(bundle):
    return (json.dumps(bundle, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def _read(root, name):
    return json.loads((root / FOLDER / name).read_text(encoding="utf-8"))


def _paragraphs(sentences, values):
    return "".join(element("p", text(sentence.format(**values))) for sentence in sentences)


def _cell(label, content, head=False):
    if head:
        return element("th", content, scope="row", role="rowheader", data_label=label)
    return element("td", content, role="cell", data_label=label)


def _rows_table(bundle, clock, caption):
    columns = ("Row", "Place as printed", "Time as printed, in UTC", "Clock label", "Position on the midline", "Basis", "Printed in")
    head = element("thead", element("tr", "".join(element("th", text(name), scope="col", role="columnheader") for name in columns),
                                    role="row"), role="rowgroup")
    body = []
    for row in bundle["anchor_rows"]["rows"]:
        if row["along_m"] is None:
            where = f"From {kilometres(row['range_m'][0])} to {kilometres(row['range_m'][1])} km"
        else:
            where = f"{kilometres(row['along_m'])} km"
        position = f"{where}. {PLACEMENT_WORDS[row['placement']]}. {closed(row['reference'])}"
        cells = (_cell(columns[0], text(row["label"]), head=True) + _cell(columns[1], text(row["place_as_printed"]))
                 + _cell(columns[2], text(row["time_as_printed"])) + _cell(columns[3], text(display_time(row["utc"], clock)))
                 + _cell(columns[4], text(position)) + _cell(columns[5], text(BASIS_WORDS[row["basis"]]))
                 + _cell(columns[6], text(closed(row["locator"]))))
        body.append(element("tr", cells, role="row", id="row-" + row["id"], data_row=row["id"], data_placement=row["placement"]))
    return element("table", element("caption", text(caption)) + head + element("tbody", "".join(body), role="rowgroup"),
                   class_="county-clock-table", role="table", id="printed-rows")


def _segments_table(bundle, clock, caption):
    """The county entries of Storm Data that the chapters of the replay come from, as printed."""
    columns = ("County", "Places as printed", "Times as printed, in CST", "Clock label at the start", "Killed", "Injured", "Printed in")
    head = element("thead", element("tr", "".join(element("th", text(name), scope="col", role="columnheader") for name in columns),
                                    role="row"), role="rowgroup")
    body = []
    for chapter in bundle["history"]["chapters"]:
        cells = (_cell(columns[0], text(chapter["title"]), head=True) + _cell(columns[1], text(chapter["place_as_printed"]))
                 + _cell(columns[2], text(f"{chapter['begins_as_printed']} to {chapter['ends_as_printed']}"))
                 + _cell(columns[3], text(display_time(chapter["utc"], clock)))
                 + _cell(columns[4], text(f"{chapter['killed']:,}")) + _cell(columns[5], text(f"{chapter['injured']:,}"))
                 + _cell(columns[6], text(closed(chapter["locator"]))))
        body.append(element("tr", cells, role="row", data_segment=chapter["id"]))
    return element("table", element("caption", text(caption)) + head + element("tbody", "".join(body), role="rowgroup"),
                   class_="county-clock-table", role="table", id="county-segment-rows")


def _notes(bundle, kind, heading):
    """The notes of one kind. A statement is a sentence of its source and stands in quotation marks."""
    quoted = kind == "source_statement"
    output = []
    for note in bundle["clock_notes"]["notes"]:
        if note["kind"] != kind:
            continue
        values = "".join(element("li", element("q" if quoted else "span", text(value["value"]), class_="anchor-note-value") + " "
                                 + element("span", text(closed(value["locator"])), class_="anchor-note-locator"))
                         for value in note["values"])
        statement = element("p", text(note["statement"])) if note["statement"] is not None else ""
        output.append(element("div", element(heading, text(note["quantity"])) + statement + element("ul", values),
                              class_="anchor-note", data_note=note["id"], data_kind=note["kind"]))
    return "".join(output)


def _joined(items):
    return " and ".join(items) if len(items) < 3 else ", ".join(items[:-1]) + " and " + items[-1]


def volume_time(name):
    """The time a volume name carries, such as 23:16:33."""
    return f"{name[-6:-4]}:{name[-4:-2]}:{name[-2:]}"


def volume_day(name):
    """The time and the day a volume name carries, such as 23:16:33 UTC on May 3."""
    return f"{volume_time(name)} UTC on {MONTHS[int(name[-11:-9]) - 1]} {int(name[-9:-7])}"


def rounded_second(utc):
    """A time the package gives to the millisecond, to the nearest second of its day."""
    moment = datetime.fromisoformat(utc.replace("Z", "+00:00")) + timedelta(milliseconds=500)
    return moment.strftime("%H:%M:%S")


def radar_values(config, bundle):
    """What the sentences on the radar volumes take from the package.

    The sentences name one gap of the archive and one point before the clock.
    A package that holds another count of either is refused, so no sentence
    outlives the package it was written for.
    """
    track = bundle["radar_track"]
    method, entries = track["method"], track["entries"]
    names = [volume["name"] for volume in config["radar_sources"]["volumes"]]
    if names != [entry["volume"] for entry in entries]:
        raise ValueError("The page lists volumes the manifest does not declare")
    points = [feature["properties"] for feature in bundle["geometry"]["features"] if feature["properties"]["role"] == RADAR_ROLE]
    placed = [entry for entry in entries if entry["result"] == "placed"]
    if [point["volume"] for point in points] != [entry["volume"] for entry in placed]:
        raise ValueError("The radar points of the package are not its placed sweeps")
    gaps = [gap for gap in track["archive"]["gaps"] if gap["after"] in names or gap["before"] in names]
    start, end = config["clock"]["start_utc"], config["clock"]["end_utc"]
    before = [point for point in points if point["utc"] < start]
    if len(gaps) != 1 or len(before) != 1 or any(point["utc"] > end for point in points) or not track["archive"]["short_files"]:
        raise ValueError("The sentences on the radar volumes do not fit this package")
    return {
        "radar": track["radar"]["id"], "volumes": len(entries),
        "first_volume": volume_day(names[0]), "last_volume": volume_day(names[-1]),
        "margin_km": f"{method['margin_m'] / 1000:g}", "pair_limit_km": f"{method['pair_limit_m'] / 1000:g}",
        "doubt_pair_limit_km": f"{method['doubt_pair_limit_m'] / 1000:g}", "floor": f"{method['floor_ms']:g}",
        "doubt_m": f"{method['doubt_m']:,.0f}",
        "placed": len(placed), "in_doubt": sum(entry["result"] == "in_doubt" for entry in entries),
        "not_placed": sum(entry["result"] == "not_placed" for entry in entries),
        "gap_from": volume_time(gaps[0]["after"]), "gap_to": volume_time(gaps[0]["before"]),
        "short_files": _joined([volume_time(item["name"]) for item in track["archive"]["short_files"]]),
        "inside": len(points) - len(before), "outside_times": before[0]["utc"][11:19],
    }


def radar_reason(entry, method, values):
    """Why a sweep gives no radar point, from its own entry and the limits of the method.

    A sweep is not placed when it has no pair or its pair stays below the
    floor. A sweep is in doubt for each changed rule that moves its center past
    the doubt distance, takes its pair below the floor or finds no pair.
    """
    floor = f"the floor of {values['floor']} m per second"
    if entry["result"] == "not_placed":
        if entry["pair"] is None:
            return "The rule finds no two gates to compare in this sweep."
        return f"The difference of the two gates stays below {floor}."
    sentences = []
    for variant in entry["variants"]:
        clauses = []
        if variant["difference_ms"] is None:
            clauses.append("the rule finds no two gates")
        else:
            if variant["away_m"] > method["doubt_m"]:
                clauses.append(f"the center moves by {variant['away_m']:,} m")
            if variant["difference_ms"] < method["floor_ms"]:
                clauses.append(f"the difference falls below {floor}")
        if clauses:
            sentences.append(f"{VARIANT_WORDS[variant['name']].format(**values)}, {' and '.join(clauses)}.")
    if not sentences:
        raise ValueError("A sweep in doubt names no changed rule that puts it in doubt")
    return " ".join(sentences)


def _radar_table(bundle, values, caption):
    """Every volume read, with its result. Only a placed sweep prints the numbers of a radar point."""
    track = bundle["radar_track"]
    columns = ("Volume", "Lowest velocity sweep, UTC", "Result", "Radar point")
    head = element("thead", element("tr", "".join(element("th", text(name), scope="col", role="columnheader") for name in columns),
                                    role="row"), role="rowgroup")
    body = []
    for entry in track["entries"]:
        sweep = f"{rounded_second(entry['sweep']['start'])} to {rounded_second(entry['sweep']['end'])}"
        if entry["result"] == "placed":
            center = entry["center"]
            point = (f"{center['utc'][11:19]} UTC. Beam center {center['height_above_antenna_m']:,} m above the antenna. "
                     f"Beam {center['beam_height_m']:,} m from top to bottom and {center['beam_width_m']:,} m from side to side. "
                     f"Range {kilometres(center['range_m'])} km.")
        else:
            point = "None. " + radar_reason(entry, track["method"], values)
        cells = (_cell(columns[0], text(entry["volume"]), head=True) + _cell(columns[1], text(sweep))
                 + _cell(columns[2], text(RESULT_WORDS[entry["result"]])) + _cell(columns[3], text(point)))
        body.append(element("tr", cells, role="row", data_volume=entry["volume"], data_result=entry["result"]))
    return element("table", element("caption", text(caption.format(**values))) + head + element("tbody", "".join(body), role="rowgroup"),
                   class_="county-clock-table", role="table", id="radar-volume-rows")


def _sources(root, config, bundle, seed):
    references = _read(root, "reference-lines.json")
    source = bundle["geometry"]["source"]
    outside = {"target": "_blank", "rel": "noopener"}
    def item(heading, words, identifier=None):
        attributes = {"id": identifier} if identifier else {}
        return element("li", element("h3", heading) + element("p", text(words)), **attributes)

    items = [item(link("NWS Norman damage path file", source["url"], **outside),
                  f"Placemark {source['placemark']}, {source['bytes']:,} bytes, SHA-256 {source['sha256']}. "
                  f"{source['rings_not_drawn']['statement']}", "source-nws-kml")]
    for entry in references["files"]:
        items.append(item(link(entry["name"], entry["url"], **outside), f"{entry['holds']}, {entry['bytes']:,} bytes, SHA-256 {entry['sha256']}."))
    items.append(item(text("Terms of the Census files"), references["statement"]))
    track, radar = bundle["radar_track"], config["radar_sources"]
    position = radar["radar_position"]
    items.append(item(link("NOAA NEXRAD Level II archive", radar["archive"], **outside),
                      f"{len(radar['volumes'])} volumes of {track['radar']['id']}, {sum(volume['bytes'] for volume in radar['volumes']):,} bytes in all. "
                      f"{track['archive']['statement']}", "source-radar-archive"))
    items.append(item(text("Position of the radar"),
                      f"{position['key']}, {position['bytes']:,} bytes, SHA-256 {position['sha256']}. {track['radar']['assumption']}",
                      "source-radar-position"))
    for paper in seed["papers"]:
        items.append(item(link(paper["citation"], paper["url"], **outside), paper["use"], "source-" + paper["id"]))
    history = bundle["history"]["source"]
    if sum(page["url"] == history["url"] for page in seed["pages"]) != 1:
        raise ValueError("The page does not list the source of its county segments once")
    if len(bundle["history"]["injured"]) != 2:
        raise ValueError("The sentence on the two counts of injured does not fit this package")
    for page in seed["pages"]:
        digest = f" The copy read has SHA-256 {history['sha256']}." if page["url"] == history["url"] else ""
        items.append(item(link(page["title"], page["url"], **outside), page["use"] + digest, "source-" + page["id"]))
    declared = [config["geography_source"]["sha256"], *(entry["sha256"] for entry in config["placement_sources"])]
    if declared != [source["sha256"], *(entry["sha256"] for entry in references["files"])]:
        raise ValueError("The page lists files the manifest does not declare")
    records = " · ".join(link(record["title"], record["url"], **outside) for record in seed["records"])
    return element("ol", "".join(items), class_="documentary-sources") + element("p", records)


def render(root, bundle=None):
    """The page as bytes, from the bundle the build computes."""
    bundle = build(root) if bundle is None else bundle
    config, anchors, seed = _read(root, "replay.json"), _read(root, "anchors.json"), _read(root, "page.json")
    if seed["event"] != EVENT or bundle["exhibit"]["id"] != EVENT:
        raise ValueError("The page belongs to a different event")
    clock = anchors["display_clock"]
    rows = bundle["anchor_rows"]["rows"]
    notes = bundle["clock_notes"]["notes"]
    if any(note["kind"] not in NOTE_KINDS for note in notes):
        raise ValueError("The page cannot show this kind of note")
    pinned = [row for row in rows if row["along_m"] is not None]
    stretches = [row for row in rows if row["along_m"] is None]
    midline = next(feature for feature in bundle["geometry"]["features"] if feature["properties"]["role"] == "derived_outline_midline")
    values = {
        "start_printed": rows[0]["time_as_printed"], "end_printed": rows[-1]["time_as_printed"],
        "start_label": display_time(rows[0]["utc"], clock), "end_label": display_time(rows[-1]["utc"], clock),
        "table_two": sum("Table 2" in row["locator"] for row in rows), "pinned": len(pinned),
        "stretch_labels": " and ".join(row["label"] for row in stretches),
        "midline_km": kilometres(midline["properties"]["cumulative_m"][-1]),
        "conflicts": sum(note["kind"] == "source_conflict" for note in notes),
        "reference_files": len(config["placement_sources"]),
        "segments_killed": sum(chapter["killed"] for chapter in bundle["history"]["chapters"]),
        "segments_injured": sum(chapter["injured"] for chapter in bundle["history"]["chapters"]),
        **radar_values(config, bundle),
    }
    sections = seed["sections"]
    replay = "reconstruction.html?" + urlencode({"event": EVENT})
    replay_link = element("p", link(seed["replay_link"], replay), class_="anchor-replay-link")
    back = '<a class="article-return" href="#article-contents">On this page</a>'

    def section(identifier, content):
        return element("section", element("h2", text(sections[identifier]["heading"])) + content + back, id=identifier)

    printed = sections["printed-times"]
    segments = sections["county-segments"]
    placement = sections["placement"]
    differences = sections["source-differences"]
    radar = sections["radar-volumes"]
    reading = (
        section("printed-times", _paragraphs(printed["before"], values) + _rows_table(bundle, clock, printed["caption"])
                + _paragraphs(printed["after"], values))
        + section("county-segments", _paragraphs(segments["before"], values) + _segments_table(bundle, clock, segments["caption"])
                  + _paragraphs(segments["after"], values))
        + section("placement", _paragraphs(placement["before"], values)
                  + element("p", text(midline["properties"]["derivation"]), class_="anchor-method")
                  + element("p", text(config["clock"]["basis"]), class_="anchor-clock-basis")
                  + _paragraphs(placement["after"], values) + replay_link)
        + section("source-differences", _paragraphs(differences["before"], values) + _notes(bundle, "source_conflict", "h3")
                  + element("h3", text(differences["statements_heading"]), class_="anchor-statements")
                  + _notes(bundle, "source_statement", "h4"))
        + section("radar-volumes", _paragraphs(radar["before"], values) + _radar_table(bundle, values, radar["caption"])
                  + _paragraphs(radar["after"], values) + replay_link)
        + section("sources", _paragraphs(sections["sources"]["before"], values) + _sources(root, config, bundle, seed))
    )
    contents = "".join(link(sections[identifier]["heading"], "#" + identifier) for identifier in sections)
    title = text(seed["title"] + " | Tornado Atlas")
    appearance = ('<div class="reading-appearance appearance-bar"><label for="reading-appearance">Appearance</label>'
                  '<select id="reading-appearance" disabled><option value="dark" selected>Obscur · Dark</option>'
                  '<option value="light">Clair · Light</option><option value="system">Use system setting</option></select></div>')
    page = f"""<!doctype html>
<html lang="en" data-appearance="dark">
<head>
  <meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{title}</title><link rel="icon" href="favicon.svg" type="image/svg+xml">
  <meta name="description" content="{text(seed['description'])}">
  <link rel="stylesheet" href="style.css"><link rel="stylesheet" href="documentary-page.css"><link rel="stylesheet" href="appearance.css"><script src="appearance.js"></script>
  <link rel="stylesheet" href="museum.css">
</head>
<body class="museum-article">
  <a class="skip" href="#main">{text(seed['skip'])}</a>
  <header><a class="brand" href="atlas.html">TORNADO ATLAS</a><!-- museum-navigation -->{navigation(root, 'bridge-creek-moore')}<!-- /museum-navigation --><span class="local">{text(seed['region'])}</span></header>
  <main id="main">
    {appearance}
    <section class="documentary-intro"><p class="eyebrow">{text(seed['eyebrow'])}</p><h1 id="bridge-creek-moore-title">{text(seed['heading'])} <span>{text(bundle['exhibit']['date'])}</span></h1>
{_paragraphs(seed['lead'], values)}{replay_link}</section>
    <div class="documentary-layout"><details class="documentary-contents" open><summary id="article-contents">On this page</summary><nav aria-label="On this page">{contents}</nav></details><div class="documentary-reading">
{reading}
</div></div>
  </main>
  <footer><span>TORNADO ATLAS</span><p>{text(seed['footer'])}</p><a href="atlas.html">Explore the collection</a></footer>
</body>
</html>
"""
    return page.encode("utf-8")


def artifacts(root):
    """The two files this event adds to the site, by their path under `web`."""
    bundle = build(root)
    config, seed = _read(root, "replay.json"), _read(root, "page.json")
    return {config["bundle"]: bundle_bytes(bundle), seed["page"]: render(root, bundle)}


def publish(root, check=False):
    written = artifacts(root)
    for relative, raw in written.items():
        path = root / "web" / relative
        if check:
            if not path.is_file() or path.read_bytes() != raw:
                raise ValueError(f"Stale Bridge Creek and Moore publication: {relative}")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
    return sorted(written)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Write the Bridge Creek and Moore bundle and page, or check the kept ones")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    here = Path(__file__).resolve().parents[1]
    publish(here, args.check)
    print("The Bridge Creek and Moore bundle and page agree with their sources." if args.check
          else "Wrote the Bridge Creek and Moore bundle and page.")
