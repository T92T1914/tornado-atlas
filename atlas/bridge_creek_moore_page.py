"""Publish the Bridge Creek and Moore bundle and the page that lists its rows.

The page is written from the bundle and from the sentences of
`exhibits/bridge-creek-moore-1999/page.json`. Every row, every note and every
digest on it comes from the bundle or the manifest, so the page prints no row
and no note the package does not hold. The sentences of the seed take their
times, counts and lengths from the bundle and the manifest. The rating and the count of killed
in the opening are words of the seed, which names the page that gives them.
The page needs no script to be read.
"""
from __future__ import annotations

import json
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
    for paper in seed["papers"]:
        items.append(item(link(paper["citation"], paper["url"], **outside), paper["use"], "source-" + paper["id"]))
    for page in seed["pages"]:
        items.append(item(link(page["title"], page["url"], **outside), page["use"], "source-" + page["id"]))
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
    }
    sections = seed["sections"]
    replay = "reconstruction.html?" + urlencode({"event": EVENT})
    replay_link = element("p", link(seed["replay_link"], replay), class_="anchor-replay-link")
    back = '<a class="article-return" href="#article-contents">On this page</a>'

    def section(identifier, content):
        return element("section", element("h2", text(sections[identifier]["heading"])) + content + back, id=identifier)

    printed = sections["printed-times"]
    placement = sections["placement"]
    differences = sections["source-differences"]
    reading = (
        section("printed-times", _paragraphs(printed["before"], values) + _rows_table(bundle, clock, printed["caption"])
                + _paragraphs(printed["after"], values))
        + section("placement", _paragraphs(placement["before"], values)
                  + element("p", text(midline["properties"]["derivation"]), class_="anchor-method")
                  + element("p", text(config["clock"]["basis"]), class_="anchor-clock-basis")
                  + _paragraphs(placement["after"], values) + replay_link)
        + section("source-differences", _paragraphs(differences["before"], values) + _notes(bundle, "source_conflict", "h3")
                  + element("h3", text(differences["statements_heading"]), class_="anchor-statements")
                  + _notes(bundle, "source_statement", "h4"))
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
