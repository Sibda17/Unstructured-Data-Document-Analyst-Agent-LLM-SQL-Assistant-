"""Offline pipeline tests; Gemini responses are mocked so no API key is required."""
import json
import os
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pandas as pd

from src.db_manager import DatabaseManager
from src.extractor import ExtractorPipeline
from src.text_to_sql import TextToSQLEngine
from src.visualizer import auto_visualize
from main import load_documents, run_ingestion, run_query


class GeminiMockedPipelineTests(unittest.TestCase):
    def test_extractor_validates_output_and_preserves_source_id(self):
        client = MagicMock()
        client.models.generate_content.return_value = SimpleNamespace(text=json.dumps({
            "doc_id": "model-changed-id",
            "category": "Billing",
            "issue_severity": "High",
            "sentiment_score": -0.8,
            "price_mentioned": 450.0,
            "summary": "Unexpected renewal charge."
        }))
        with patch("src.extractor.genai.Client", return_value=client):
            extractor = ExtractorPipeline(api_key="test-key")
            result = extractor.extract_document({
                "doc_id": "DOC-1",
                "text": "I was charged $450 unexpectedly.",
                "timestamp": "2026-07-01"
            })
        self.assertEqual(result["doc_id"], "DOC-1")
        self.assertEqual(result["timestamp"], "2026-07-01")
        self.assertEqual(result["price_mentioned"], 450.0)

    def test_extractor_rejects_invalid_model_output(self):
        client = MagicMock()
        client.models.generate_content.return_value = SimpleNamespace(text='{"doc_id":"x"}')
        with patch("src.extractor.genai.Client", return_value=client):
            extractor = ExtractorPipeline(api_key="test-key")
            with self.assertRaises(Exception):
                extractor.extract_document({"doc_id": "DOC-1", "text": "Help", "timestamp": ""})

    def test_sql_engine_rejects_non_select_response(self):
        client = MagicMock()
        client.models.generate_content.return_value = SimpleNamespace(text="DROP TABLE support_tickets")
        with patch("src.text_to_sql.genai.Client", return_value=client):
            engine = TextToSQLEngine(api_key="test-key")
            with self.assertRaises(ValueError):
                engine.generate_sql("remove all records")

    def test_mocked_end_to_end_ingest_query(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "input.json"
            source.write_text(json.dumps([{
                "doc_id": "DOC-1",
                "text": "Customer was charged $50 and is unhappy.",
                "timestamp": "2026-07-01"
            }]), encoding="utf-8")
            extracted = [{
                "doc_id": "DOC-1", "category": "Billing", "issue_severity": "Medium",
                "sentiment_score": -0.5, "price_mentioned": 50.0,
                "summary": "Customer disputes a charge.", "timestamp": "2026-07-01"
            }]
            with patch("main.ExtractorPipeline") as extractor_cls:
                extractor_cls.return_value.batch_extract.return_value = extracted
                self.assertEqual(run_ingestion(source, str(root / "db.sqlite")), 1)
            with patch("main.TextToSQLEngine") as sql_cls:
                sql_cls.return_value.generate_sql.return_value = (
                    "SELECT category, COUNT(*) AS ticket_count FROM support_tickets GROUP BY category"
                )
                result = run_query("Count by category", str(root / "db.sqlite"), visualize=False)
            self.assertEqual(result.iloc[0]["ticket_count"], 1)

    def test_visualizer_handles_aggregation_and_table_fallback(self):
        chart = auto_visualize(pd.DataFrame({"category": ["Billing", "Outage"], "count": [2, 1]}), show=False)
        self.assertIsNotNone(chart)
        import matplotlib.pyplot as plt
        plt.close(chart)
        fallback = auto_visualize(pd.DataFrame({"doc_id": ["A"], "summary": ["Issue"]}), show=False)
        self.assertIsNone(fallback)


class InputValidationTests(unittest.TestCase):
    def test_invalid_input_json_shape_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "bad.json"
            path.write_text('{"not":"a list"}', encoding="utf-8")
            with self.assertRaises(ValueError):
                load_documents(path)


if __name__ == "__main__":
    unittest.main()
