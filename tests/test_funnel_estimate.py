import copy
import json
import unittest
from pathlib import Path

from atlas.event_package import validate_replay
from atlas.funnel_estimate import condensation_level, load_funnel_estimate, validate_funnel_estimate

ROOT = Path(__file__).resolve().parents[1]


class FunnelEstimateTests(unittest.TestCase):
    def setUp(self):
        self.record = load_funnel_estimate(ROOT, "el-reno-2013")
        self.bundle = json.loads((ROOT / "web/data.json").read_text(encoding="utf-8"))
        self.widths = self.bundle["reported_widths"]
        self.config = json.loads((ROOT / "web/events/el-reno-2013.json").read_text(encoding="utf-8"))
        self.config.pop("bundle_sha256")

    def check(self, record, widths=None):
        return validate_funnel_estimate(record, "el-reno-2013", self.widths if widths is None else widths)

    def test_record_is_an_estimate_from_the_fitted_vortex(self):
        self.assertIs(self.check(self.record), self.record)
        self.assertEqual(self.record["kind"], "estimate")
        profile = self.record["profile"]
        self.assertEqual((profile["form"], profile["peak_speed_m_s"], profile["peak_radius_m"], profile["source_id"]),
                         ("burgers_rott", 81.5, 800, "bluestein-2018"))
        self.assertEqual(self.record["top_metres"], 450)
        self.assertEqual([source["url"] for source in self.record["sources"]], ["https://doi.org/10.1175/MWR-D-18-0073.1"])

    def test_published_bundle_carries_the_record_unchanged(self):
        self.assertEqual(self.bundle["funnel_estimate"], self.record)
        validate_replay(self.config, self.bundle)

    def test_fitted_levels_are_the_ones_the_design_note_prints(self):
        # Worked out here without the browser module, so the two have to agree.
        levels = [condensation_level(self.record["profile"], width["metres"]) for width in self.widths["widths"]]
        self.assertEqual([round(level) for level in levels], [1057, 928])
        self.assertAlmostEqual(levels[0], 1056.71, places=2)
        self.assertAlmostEqual(levels[1], 928.05, places=2)

    def test_no_word_a_visitor_reads_calls_it_a_reconstruction_or_cites_a_rating(self):
        for key in ("tag", "statement", "assumption", "limits"):
            self.assertNotRegex(self.record[key], r"(?i)reconstruct|rating|\bEF[0-5]")
        self.assertRegex(self.record["tag"], r"^Estimate\b")
        note = (ROOT / "docs/el-reno-funnel-estimate.md").read_text(encoding="utf-8")
        self.assertIn("81.5 m per second", note)
        self.assertIn("| about 500 m | 1,057 m |", note)
        self.assertIn("| about 800 m | 928 m |", note)

    def test_the_estimate_is_no_appearance_window_and_changes_no_coverage(self):
        # An estimate is counted apart from a reconstruction. The appearance
        # timeline still registers no window, and the package declares the same coverage.
        timeline = self.bundle["appearance_timeline"]
        self.assertEqual(timeline["windows"], [])
        self.assertNotIn("estimate", json.dumps(timeline).lower())
        self.assertEqual(self.config["coverage"]["appearance"], "bounded_timeline")
        self.assertNotIn("funnel_estimate", json.dumps(self.config))

    def test_bundle_refuses_an_estimate_without_reported_widths(self):
        bundle = copy.deepcopy(self.bundle)
        del bundle["reported_widths"]
        with self.assertRaisesRegex(ValueError, "needs the reported widths it is sized by"):
            validate_replay(self.config, bundle)
        del bundle["funnel_estimate"]
        validate_replay(self.config, bundle)

    def test_bundle_without_the_estimate_keeps_its_reported_widths(self):
        bundle = copy.deepcopy(self.bundle)
        del bundle["funnel_estimate"]
        validate_replay(self.config, bundle)

    def test_an_event_without_a_record_has_none(self):
        self.assertFalse((ROOT / "exhibits/joplin-2011/funnel-estimate.json").exists())
        self.assertIsNone(load_funnel_estimate(ROOT, "joplin-2011"))

    def test_records_that_drop_the_label_the_source_or_the_numbers_are_refused(self):
        def top(key, value):
            return lambda record: record.__setitem__(key, value)

        def profile(key, value):
            return lambda record: record["profile"].__setitem__(key, value)

        def source(key, value):
            return lambda record: record["sources"][0].__setitem__(key, value)

        def swap(key, old, new):
            def edit(record):
                self.assertIn(old, record[key])
                record[key] = record[key].replace(old, new)
            return edit

        def higher_top(record):
            record["top_metres"] = 950
            record["limits"] = record["limits"].replace("drawn to 450 m", "drawn to 950 m")

        cases = {
            ("another event", "different event or schema"): top("event", "joplin-2011"),
            ("an unknown top field", "different event or schema"): top("note", "x"),
            ("another schema", "different event or schema"): top("schema", 2),
            ("another kind", "its kind, its surface"): top("kind", "reconstruction"),
            ("another surface", "its kind, its surface"): top("surface", "maximum_wind"),
            ("a width from a rating", "its kind, its surface"): top("sized_by", "rating"),
            ("another placement", "its kind, its surface"): top("placement", "surveyed_position"),
            ("no sources", "bounded source list"): top("sources", []),
            ("an unknown source field", "Unsupported funnel estimate source fields"): source("title", "x"),
            ("a repeated source", "distinct identities"):
                lambda record: record["sources"].append(copy.deepcopy(record["sources"][0])),
            ("a plain HTTP source address", "plain HTTPS address"): source("url", "http://doi.org/10.1175/MWR-D-18-0073.1"),
            ("a source without a citation", "plain HTTPS address"): source("citation", ""),
            ("another profile form", "Unsupported funnel estimate profile"): profile("form", "rankine"),
            ("an unknown profile field", "Unsupported funnel estimate profile"): profile("rating", "EF3"),
            ("a speed in hundredths", "tenths of a metre per second"): profile("peak_speed_m_s", 81.55),
            ("a speed given as text", "tenths of a metre per second"): profile("peak_speed_m_s", "81.5"),
            ("a true or false speed", "tenths of a metre per second"): profile("peak_speed_m_s", True),
            ("a speed past the bound", "tenths of a metre per second"): profile("peak_speed_m_s", 151),
            ("a fractional radius", "whole metres"): profile("peak_radius_m", 800.5),
            ("an undeclared profile source", "does not declare"): profile("source_id", "someone-else"),
            ("no place in the source", "does not declare"): profile("locator", " "),
            ("a fractional top", "height of its top"): top("top_metres", 450.5),
            ("a top below the bound", "height of its top"): top("top_metres", 10),
            ("no assumption", "tag, statement, assumption and limits"): top("assumption", ""),
            ("a tag with a character that does not show", "tag, statement, assumption and limits"):
                top("tag", "Estimate\u200b"),
            ("a tag that drops the word estimate", "must say estimate"): swap("tag", "Estimate from", "Surface from"),
            ("a statement that drops the word estimate", "must say estimate"):
                swap("statement", "An estimate of", "A picture of"),
            ("a tag that drops the source", "must say estimate"):
                swap("tag", "Bluestein and colleagues (2018)", "a radar study"),
            ("a tag that drops the assumption", "what is assumed"): swap("tag", "Assumed to meet", "Meets"),
            ("an assumption that assumes nothing", "what is assumed"): swap("assumption", "assumed", "known"),
            ("a statement with another speed", "speed and the radius"):
                swap("statement", "81.5 m per second", "70 m per second"),
            ("a statement with another radius", "speed and the radius"): swap("statement", "about 800 m ", "about 600 m "),
            ("limits with another top", "height the drawing stops at"): swap("limits", "drawn to 450 m", "drawn to 300 m"),
            ("a tag that says reconstruction", "never called a reconstruction"):
                lambda record: record.__setitem__("tag", record["tag"] + " A reconstruction."),
            ("limits that say reconstructed", "never called a reconstruction"):
                lambda record: record.__setitem__("limits", record["limits"] + " Reconstructed from radar."),
            # The build and the browser have to refuse the same records, so the two
            # cases their own rules once read differently are held here and in the browser's test.
            ("a tag whose estimate holds a long s", "must say estimate"):
                swap("tag", "Estimate from", "E" + chr(0x17F) + "timate from"),
            ("an impossible review date", "review date"): top("reviewed_on", "2026-02-30"),
            ("a review date in year 0", "review date"): top("reviewed_on", "0000-01-01"),
            ("a top above the fitted level", "below the fitted condensation level"): higher_top,
        }
        # Each case is refused for its own reason, so a missing rule cannot hide behind another.
        for (name, reason), edit in cases.items():
            record = copy.deepcopy(self.record)
            edit(record)
            with self.subTest(name), self.assertRaisesRegex(ValueError, reason):
                self.check(record)
        for bad in (None, [], "record"):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "different event or schema"):
                self.check(bad)
        for reported in ({}, {"widths": []}, []):
            with self.subTest(reported=reported), self.assertRaisesRegex(ValueError, "needs the reported widths"):
                validate_funnel_estimate(copy.deepcopy(self.record), "el-reno-2013", reported)


if __name__ == "__main__":
    unittest.main()
