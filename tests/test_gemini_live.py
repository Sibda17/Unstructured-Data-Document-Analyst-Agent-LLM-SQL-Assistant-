"""Opt-in live Gemini smoke test.

Run only when you have explicitly configured GEMINI_API_KEY:
RUN_GEMINI_INTEGRATION=1 python -m unittest discover -s tests -p "test_gemini_live.py" -v
"""
import os
import unittest

from src.extractor import ExtractorPipeline
from src.text_to_sql import TextToSQLEngine
from src.db_manager import DatabaseManager
import tempfile


@unittest.skipUnless(
    os.getenv("RUN_GEMINI_INTEGRATION") == "1" and os.getenv("GEMINI_API_KEY"),
    "Set RUN_GEMINI_INTEGRATION=1 and GEMINI_API_KEY to run the live Gemini smoke test."
)
class LiveGeminiSmokeTest(unittest.TestCase):
    def test_extract_then_generate_read_only_sql(self):
        document = {
            "doc_id": "LIVE-SMOKE-001",
            "text": "Customer reports an unexpected $25 billing charge and is unhappy.",
            "timestamp": "2026-12-17"
        }
        extracted = ExtractorPipeline().extract_document(document)
        self.assertEqual(extracted["doc_id"], document["doc_id"])
        self.assertGreaterEqual(extracted["sentiment_score"], -1)
        self.assertLessEqual(extracted["sentiment_score"], 1)

        with tempfile.TemporaryDirectory() as temp:
            db = DatabaseManager(f"{temp}/live.db")
            db.insert_records([extracted])
            sql = TextToSQLEngine().generate_sql("Count the number of tickets")
            result = db.execute_query(sql)
            self.assertFalse(result.empty)


if __name__ == "__main__":
    unittest.main()
