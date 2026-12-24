"""The collection figure in the README shows the counts the published data holds.

A rebuild that changes a count fails here until the figure is drawn again, so the
README never shows a collection the site no longer has.
"""

import json
import re
import unittest
from pathlib import Path

from atlas.archive import dossiers

ROOT = Path(__file__).resolve().parents[1]


def load(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


class AtlasOverviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = load("docs/atlas-overview.json")
        catalogue = load("web/catalogue/index.json")
        us = catalogue["coverage"]
        years = sorted(int(year) for year in us["by_year"])
        mapped = sum(1 for record in catalogue["records"] if record.get("point") is not None)
        jma = load("web/jma-cases/index.json")["coverage"]
        china = load("web/china-cases/index.json")["coverage"]
        # Each exhibit title ends with the year of its tornado. The panel names source
        # dossiers as its source, so it counts the events that have one. An event with a
        # replay and no dossier is a geographic replay and is not an exhibit here.
        with_dossier = {doc["id"] for doc in dossiers(ROOT)}
        storms = [int(re.search(r"(\d{4})$", event["title"]).group(1))
                  for event in load("exhibits/events.json")["events"] if event["id"] in with_dossier]
        noaa, jma_name = "NOAA Storm Events Database", "Japan Meteorological Agency"
        cls.expected = [
            {"title": "United States", "figures": [
                {"value": f"{us['current_source_records']:,}",
                 "unit": f"records from {years[0]} to {years[-1]}", "source": noaa},
                {"value": f"{mapped:,}", "unit": "records with a map position", "source": noaa}]},
            {"title": "Japan", "figures": [
                {"value": f"{jma['source_cases']:,}",
                 "unit": f"cases from {min(jma['occurrence_years'])} to {max(jma['occurrence_years'])}",
                 "source": jma_name},
                {"value": f"{jma['classified_tornado_records']:,}", "unit": "cases classified as tornadoes",
                 "source": jma_name}]},
            {"title": "China", "figures": [
                {"value": f"{china['source_cases']:,}",
                 "unit": f"cases from {min(china['occurrence_years'])} to {max(china['occurrence_years'])}",
                 "source": "Zhang and colleagues, version 2"}]},
            {"title": "Tornado exhibits", "figures": [
                {"value": f"{len(storms)}", "unit": f"tornadoes from {min(storms)} to {max(storms)}",
                 "source": "Source dossiers in the Atlas"}]},
        ]

    @staticmethod
    def words(panel):
        return " ".join(part for item in panel["figures"]
                        for part in (item["value"], item["unit"], item["source"]))

    def test_figure_counts_match_the_published_data(self):
        self.assertEqual(self.config["panels"], self.expected)

    def test_rendered_figure_carries_the_config_lines(self):
        receipt = load("docs/atlas-overview-rendering.json")
        for layout in ("wide", "narrow"):
            rendered = receipt["layouts"][layout]["rendered_body_lines"]
            self.assertEqual([" ".join(lines) for lines in rendered],
                             [self.words(panel) for panel in self.expected])

    def test_each_count_is_a_bold_figure_at_title_size(self):
        # Rule 2 of the infographic rules: a number in Bold 700 at title size, with its
        # unit and its source in Regular below it. The receipt reads the style back
        # from the drawn labels.
        receipt = load("docs/atlas-overview-rendering.json")
        self.assertEqual(receipt["fonts"]["Bold"]["weight"], 700)
        for layout in ("wide", "narrow"):
            style = receipt["layouts"][layout]["figure_style"]
            (title_face, title_points), = style["title"]
            self.assertEqual(style["values"], [["Bold", title_points]])
            self.assertEqual([face for face, points in style["units_and_sources"]], ["Regular"])
        for panel in self.config["panels"]:
            for item in panel["figures"]:
                self.assertRegex(item["value"], r"^\d[\d,]*$")
                self.assertNotIn(item["value"], item["unit"] + " " + item["source"])

    def test_figure_is_an_overview_without_a_route(self):
        self.assertIs(self.config["arrows"], False)
        self.assertEqual(self.config["kind"], "collection overview")
        receipt = load("docs/atlas-overview-rendering.json")
        self.assertEqual(receipt["kind"], "collection overview")
        self.assertEqual(receipt["adapter"], self.config["adapter"])
        self.assertEqual(receipt["adapter"], load("docs/mechanism.json")["adapter"])

    def test_readme_shows_the_figure_and_its_counts(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertNotIn("mechanism-obscur", readme)
        for layout in ("wide", "narrow"):
            self.assertIn(f"docs/atlas-overview-obscur-{layout}.png", readme)
        alt = re.search(r'<img src="docs/atlas-overview-obscur-narrow\.png"[^>]* alt="([^"]+)"', readme).group(1)
        numbers = set(re.findall(r"(?<![\d,])\d[\d,]*(?![\d,])", alt.replace(", ", " ")))
        for panel in self.expected:
            for number in re.findall(r"\d[\d,]*", self.words(panel)):
                self.assertIn(number, numbers)


if __name__ == "__main__":
    unittest.main()
