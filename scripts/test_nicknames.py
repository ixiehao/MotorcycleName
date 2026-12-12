"""Regression checks for nickname provenance and precise model references."""
import copy
import unittest

from build import apply_nicknames


class NicknameTests(unittest.TestCase):
    def setUp(self):
        self.models = [{"id": "model:suzuki:gsx250r"}]
        self.entries = [{"id": self.models[0]["id"], "aliases": [{
            "name": "小小R", "language": "zh-CN", "region": "CN",
            "source_url": "https://m.58moto.com/news/12168630",
            "source_title": "GSX250R", "evidence": "文章以小小R指代GSX250R。",
            "checked_at": "2026-12-12",
        }]}]

    def test_attaches_without_changing_official_name(self):
        self.models[0]["names"] = {"en": "GSX250R"}
        result = apply_nicknames(self.models, self.entries)
        self.assertEqual(result[0]["names"], {"en": "GSX250R"})
        self.assertEqual(result[0]["nicknames"][0]["name"], "小小R")

    def test_rejects_unknown_model(self):
        self.entries[0]["id"] = "model:suzuki:unknown"
        with self.assertRaises(ValueError):
            apply_nicknames(self.models, self.entries)

    def test_rejects_missing_provenance_and_bad_dates(self):
        for field, value in [("evidence", ""), ("source_title", ""),
                             ("checked_at", "2026-02-30"), ("source_url", "javascript:alert(1)")]:
            entries = copy.deepcopy(self.entries)
            entries[0]["aliases"][0][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                apply_nicknames(self.models, entries)

    def test_rejects_duplicate_but_keeps_region_variants(self):
        alias = copy.deepcopy(self.entries[0]["aliases"][0])
        self.entries[0]["aliases"].append(alias)
        with self.assertRaises(ValueError):
            apply_nicknames(self.models, self.entries)
        alias["region"] = "TW"
        self.assertEqual(len(apply_nicknames(self.models, self.entries)[0]["nicknames"]), 2)


if __name__ == "__main__":
    unittest.main()
