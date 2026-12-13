"""Regressions from 2026-12-12 UNTESTED sweep (axe/FP-FN)."""
import unittest

from forge.breadcrumb_booster import scan
from forge.christmas import evaluate
from forge.metadata_game import contradictions, detect_c2pa_markers
from forge.seam_spotter import spot
from forge.stylometry_extremes import counts


class UntestedFixes(unittest.TestCase):
    def test_seam_curly_and_does_not(self):
        self.assertTrue(spot("the rule doesn’t cover this")["findings"])
        self.assertTrue(spot("the policy does not cover this")["findings"])
        self.assertTrue(spot("a third-party will file it")["findings"])

    def test_counts_contractions_and_type(self):
        c = counts("I'm sure we've won; she's gone and they'll follow us.")
        self.assertGreaterEqual(c["first_person"], 3)
        self.assertGreaterEqual(c["third_person"], 2)
        with self.assertRaises(TypeError):
            counts(None)

    def test_breadcrumb_prefixed_key_and_placeholder(self):
        self.assertTrue(scan("client_secret = abcdef123456")["findings"])
        self.assertTrue(scan("AWS_SECRET_ACCESS_KEY=abcdef123456")["findings"])
        self.assertFalse(scan("api_key=${API_KEY}")["findings"])
        self.assertFalse(scan("password: ********")["findings"])
        self.assertFalse(scan("token: null")["findings"])

    def test_contradictions_extra_and_numeric(self):
        out = contradictions([{"id": 1, "claim": {"a": 1},
                               "observed": {"a": 1.0, "b": 2}}])[0]
        self.assertEqual(out["contradictions"], [])
        self.assertEqual(out["extra_observed"], ["b"])

    def test_c2pa_app11_requires_jumb(self):
        seg = b"JPxx" + b"\x00" * 8
        jpeg = b"\xff\xd8\xff\xeb" + (len(seg) + 2).to_bytes(2, "big") + seg + b"\xff\xd9"
        self.assertEqual(detect_c2pa_markers(jpeg)["markers"], [])
        seg2 = b"JPjumb" + b"\x00" * 6
        jpeg2 = b"\xff\xd8\xff\xeb" + (len(seg2) + 2).to_bytes(2, "big") + seg2 + b"\xff\xd9"
        self.assertTrue(detect_c2pa_markers(jpeg2)["markers"])

    def test_christmas_normalisation(self):
        base = {"name": "Some RPG", "platform": "PS5", "format": "physical disc",
                "genre": "Action RPG", "difficulty": "easy", "era": "modern"}
        self.assertTrue(evaluate(base)["eligible"])
        self.assertFalse(evaluate({**base, "name": "GTAVI"})["eligible"])
        self.assertFalse(evaluate({**base, "platform": "PC"})["eligible"])
        self.assertFalse(evaluate({**base, "difficulty": "hard mode"})["eligible"])
        self.assertFalse(evaluate({**base, "era": "remaster"})["eligible"])


if __name__ == "__main__":
    unittest.main()

class ReviewRegressions(unittest.TestCase):
    def test_breadcrumb_no_suffix_fp_json_ok(self):
        for t in ("secretary: Jane", "tokenizer=bert", "tokens=4096",
                  "passwordless=enabled"):
            self.assertFalse(scan(t)["findings"], t)
        self.assertTrue(scan('{"api_key": "sk-live-123"}')["findings"])
        self.assertTrue(scan("api_key=exampleX9f8e7")["findings"])

    def test_christmas_review_cases(self):
        base = {"name": "Some RPG", "platform": "PS5 Pro",
                "format": "physical disc", "genre": "Action RPG",
                "difficulty": "easy", "era": "modern"}
        self.assertTrue(evaluate(base)["eligible"])
        self.assertFalse(evaluate({**base, "genre": "non-RPG"})["eligible"])
        self.assertFalse(evaluate({**base, "format": "physical/digital bundle"})["eligible"])
        self.assertTrue(evaluate({**base, "difficulty": "not hard"})["eligible"])
        self.assertTrue(evaluate({**base, "platform": "PlayStation 5"})["eligible"])
