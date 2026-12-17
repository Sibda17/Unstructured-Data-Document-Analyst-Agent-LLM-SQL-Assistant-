import tempfile
import unittest
from pathlib import Path
from src.db_manager import DatabaseManager


def record(doc_id):
    return {"doc_id": doc_id, "category": "Billing", "issue_severity": "Medium",
            "sentiment_score": -0.4, "price_mentioned": 12.5,
            "summary": "Customer queried a charge.", "timestamp": "2026-01-01"}


class DatabaseManagerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = DatabaseManager(str(Path(self.temp.name) / "nested" / "test.db"))

    def tearDown(self):
        self.temp.cleanup()

    def test_upsert_preserves_other_rows(self):
        self.db.insert_records([record("A"), record("B")])
        updated = record("A")
        updated["summary"] = "Updated"
        self.db.insert_records([updated])
        result = self.db.execute_query("SELECT doc_id, summary FROM support_tickets ORDER BY doc_id")
        self.assertEqual(result["doc_id"].tolist(), ["A", "B"])
        self.assertEqual(result.loc[0, "summary"], "Updated")

    def test_rejects_mutating_sql(self):
        self.db.insert_records([record("A")])
        with self.assertRaises(ValueError):
            self.db.execute_query("DELETE FROM support_tickets")

    def test_rejects_multiple_statements(self):
        with self.assertRaises(ValueError):
            self.db.execute_query("SELECT 1; DROP TABLE support_tickets")

    def test_validates_sentiment(self):
        bad = record("A")
        bad["sentiment_score"] = 2
        with self.assertRaises(ValueError):
            self.db.insert_records([bad])


if __name__ == "__main__":
    unittest.main()
