"""Protect regional scooter inventory and Suzuki brand filtering."""
import unittest

from build import collect_models


class RegionalInventoryTests(unittest.TestCase):
    def test_jinan_suzuki_scooters_are_visible_under_suzuki(self):
        models = {model["id"]: model for model in collect_models()}
        for code in ("uy125", "uu125", "ue125", "us125"):
            with self.subTest(code=code):
                model = models["model:qingqi:" + code]
                self.assertEqual(model["brand"], "Suzuki")
                self.assertEqual(model["manufacturer"], "济南轻骑铃木")
                self.assertTrue(model["source_url"].startswith("https://"))
        for code in ("gixxer-155", "gs125"):
            with self.subTest(code=code):
                model = models["model:qingqi:" + code]
                self.assertEqual(model["brand"], "Suzuki")
                self.assertTrue(model["source_url"].startswith("https://"))

    def test_taiwan_scooters_have_individual_records_and_sources(self):
        models = {model["id"]: model for model in collect_models()}
        for code in ("saluto-125", "sui-125", "swish-125", "nex-125"):
            with self.subTest(code=code):
                model = models["model:suzuki:" + code]
                self.assertEqual(model["brand"], "Suzuki")
                self.assertEqual(model["market"], "TW")
                self.assertIn("suzukimotor.com.tw", model["source_url"])


if __name__ == "__main__":
    unittest.main()
