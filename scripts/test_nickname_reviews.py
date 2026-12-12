import json
import tempfile
import unittest
from pathlib import Path

from import_nickname_reviews import merge_batches


class ReviewImportTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "data").mkdir()
        (self.root / ".research").mkdir()
        self.nicknames = self.root / "data/model_nicknames.json"
        self.audit = self.root / ".research/nickname-research-2026-12-12.json"
        self.nicknames.write_text('{"models": []}')
        self.audit.write_text(json.dumps({"models": [{"id": "model:test:one", "status": "pending_individual_review"}]}))
        self.batch = {"reviews": [{"id": "model:test:one", "queries": ["Test One motorcycle nickname"],
                     "outcome": "searched_no_confirmed_alias", "checked_at": "2026-12-12"}], "models": []}

    def test_review_is_idempotent_and_preserves_queries(self):
        merge_batches(self.root, [self.batch])
        first = self.audit.read_text()
        merge_batches(self.root, [self.batch])
        self.assertEqual(first, self.audit.read_text())
        entry = json.loads(first)["models"][0]
        self.assertEqual(entry["status"], "searched_no_confirmed_alias")
        self.assertEqual(entry["individual_review"]["queries"], ["Test One motorcycle nickname"])

    def test_unknown_id_does_not_write(self):
        before = self.audit.read_text()
        self.batch["reviews"][0]["id"] = "model:wrong:id"
        with self.assertRaises(ValueError):
            merge_batches(self.root, [self.batch])
        self.assertEqual(before, self.audit.read_text())

    def test_missing_query_does_not_mark_reviewed(self):
        self.batch["reviews"][0]["queries"] = []
        with self.assertRaises(ValueError):
            merge_batches(self.root, [self.batch])
        self.assertEqual(json.loads(self.audit.read_text())["models"][0]["status"], "pending_individual_review")

    def test_new_checkout_creates_local_ledger_from_inventory(self):
        self.audit.unlink()
        models = self.root / "data/models"
        models.mkdir()
        (models / "test.json").write_text(json.dumps({"models": [{"id": "model:test:one", "brand": "Test"}]}))
        merge_batches(self.root, [self.batch])
        self.assertEqual(json.loads(self.audit.read_text())["progress"]["individually_searched_models"], 1)
        self.assertFalse((self.root / "docs").exists())


if __name__ == "__main__":
    unittest.main()
