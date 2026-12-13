import unittest
from forge.space_experiment import analyze_space, render_html, simulate


class Space(unittest.TestCase):
    def test_no_baseline_negative_unknown(self):
        r = analyze_space(["auth function"])
        self.assertIsNone(r["negative_space"])
        self.assertTrue(r["unknown"])
        self.assertIsNone(r["verdict"])

    def test_baseline_negative(self):
        r = analyze_space(["auth"], expected=["auth", "rate limit", "audit log"])
        self.assertEqual(r["negative_space"], ["rate limit", "audit log"])

    def test_relational_gap(self):
        r = analyze_space(["frontend", "api"], relations=[
            ("frontend", "api", ""), ("api", "frontend", "api validates")])
        self.assertTrue(r["relational_space"][0]["responsibility_gap"])
        self.assertFalse(r["relational_space"][1]["responsibility_gap"])

    def test_opposite_channels_variant_a(self):
        s = simulate(("a",))["variants"]["a"]
        self.assertEqual(s["human_ocr"], "do_screenshot")
        self.assertEqual(s["dom_text_content"], "do_screenshot")
        self.assertEqual(s["metadata_scraper"], "do_not_screenshot")
        self.assertEqual(s["naive_scraper_raw"], "both_contradiction")

    def test_control_variant_b_swaps(self):
        s = simulate(("b",))["variants"]["b"]
        self.assertEqual(s["human_ocr"], "do_not_screenshot")
        self.assertEqual(s["metadata_scraper"], "do_screenshot")
        self.assertEqual(s["naive_scraper_raw"], "both_contradiction")

    def test_disclosed_harmless_no_external(self):
        page = render_html("a")
        self.assertIn("Disclosed harmless experiment", page)
        self.assertNotIn("http://", page)
        self.assertNotIn("https://", page)
        self.assertNotIn("<script", page)
        r = simulate()
        self.assertTrue(r["harmless"] and r["disclosed"])
        self.assertFalse(r["external_callback"])
        self.assertIsNone(r["verdict"])

    def test_example_matches_render(self):
        import pathlib
        ex = pathlib.Path("examples/opposite-instructions.html").read_text()
        self.assertEqual(ex, render_html("a"))

    def test_analyze_bounds(self):
        with self.assertRaises(ValueError):
            analyze_space("auth")
        with self.assertRaises(ValueError):
            analyze_space(iter(["x"] * 5000))
        r = analyze_space(["Auth"], expected=["auth", "auth"])
        self.assertEqual(r["negative_space"], ["auth"])  # case-sensitive, deduped

    def test_bounds(self):
        with self.assertRaises(ValueError):
            render_html("c")
        with self.assertRaises(ValueError):
            analyze_space(["x"] * 1001)


if __name__ == "__main__":
    unittest.main()
