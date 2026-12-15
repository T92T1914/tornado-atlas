"""The collection figure in the README shows the counts the published data holds.

A rebuild that changes a count fails here until the figure is drawn again, so the
README never shows a collection the site no longer has.
"""

import json
import re
import unittest
from pathlib import Path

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
        # Each exhibit title ends with the year of its tornado.
        storms = [int(re.search(r"(\d{4})$", event["title"]).group(1))
                  for event in load("exhibits/events.json")["events"]]
        cls.expected = [
            {"title": "United States", "lines": [
                f"{us['current_source_records']:,} NOAA records", f"{mapped:,} on the map",
                f"{years[0]} to {years[-1]}"]},
            {"title": "Japan and China", "lines": [
                f"{jma['source_cases']:,} JMA cases", f"{jma['classified_tornado_records']:,} tornadoes",
                f"{min(jma['occurrence_years'])} to {max(jma['occurrence_years'])}",
                f"{china['source_cases']:,} China cases",
                f"{min(china['occurrence_years'])} to {max(china['occurrence_years'])}"]},
            {"title": "Tornado exhibits", "lines": [
                f"{len(storms)} tornadoes", f"{min(storms)} to {max(storms)}", "Source dossiers"]},
        ]

    def test_figure_counts_match_the_published_data(self):
        self.assertEqual(self.config["panels"], self.expected)

    def test_rendered_figure_carries_the_config_lines(self):
        receipt = load("docs/atlas-overview-rendering.json")
        for layout in ("wide", "narrow"):
            rendered = receipt["layouts"][layout]["rendered_body_lines"]
            self.assertEqual([" ".join(lines) for lines in rendered],
                             [" ".join(panel["lines"]) for panel in self.expected])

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
            for number in re.findall(r"\d[\d,]*", " ".join(panel["lines"])):
                self.assertIn(number, numbers)


if __name__ == "__main__":
    unittest.main()
