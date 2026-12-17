"""Command-line entry point for document ingestion and analysis."""
import argparse
import json
import logging
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from src.db_manager import DatabaseManager
from src.extractor import ExtractorPipeline
from src.text_to_sql import TextToSQLEngine
from src.visualizer import auto_visualize

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger("document_analyst")


def load_documents(path: Path) -> list[dict]:
    try:
        with path.open("r", encoding="utf-8") as handle:
            data = json.load(handle)
    except FileNotFoundError as exc:
        raise FileNotFoundError(f"Input file not found: {path}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"Input file is not valid JSON (line {exc.lineno}, column {exc.colno}).") from exc
    if not isinstance(data, list) or not all(isinstance(item, dict) for item in data):
        raise ValueError("Input JSON must be a list of document objects.")
    for index, item in enumerate(data):
        if not isinstance(item.get("doc_id"), str) or not item["doc_id"].strip():
            raise ValueError(f"Document at index {index} needs a non-empty string doc_id.")
        if not isinstance(item.get("text"), str) or not item["text"].strip():
            raise ValueError(f"Document {item['doc_id']} needs non-empty text.")
    return data


def run_ingestion(input_path: Path, db_path: str) -> int:
    documents = load_documents(input_path)
    if not documents:
        logger.warning("Input contains no documents; nothing to ingest.")
        return 0
    records = ExtractorPipeline().batch_extract(documents)
    failed = len(documents) - len(records)
    if not records:
        raise RuntimeError("No documents were extracted successfully; database was not changed.")
    count = DatabaseManager(db_path).insert_records(records)
    logger.info("Stored %d record(s); %d document(s) failed extraction.", count, failed)
    return count


def run_query(question: str, db_path: str, visualize: bool = True):
    if not question or not question.strip():
        raise ValueError("Please provide a question with --query.")
    sql = TextToSQLEngine().generate_sql(question)
    logger.info("Generated SQL: %s", sql)
    results = DatabaseManager(db_path).execute_query(sql)
    if results.empty:
        logger.info("The query returned no rows.")
        return results
    print(results.to_string(index=False))
    if visualize:
        auto_visualize(results, query_title=question)
    return results


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Extract, query, and visualize support-ticket documents with Gemini."
    )
    parser.add_argument("--input", type=Path, default=Path("data/raw_documents.json"))
    parser.add_argument("--db", default="data/processed_database.db")
    parser.add_argument("--ingest", action="store_true", help="Extract and store documents.")
    parser.add_argument("--query", help="Ask a natural-language question about stored documents.")
    parser.add_argument("--no-visualize", action="store_true", help="Print results without a chart.")
    return parser


def main(argv=None) -> int:
    load_dotenv()
    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.ingest and not args.query:
        parser.print_help()
        return 0
    if not os.getenv("GEMINI_API_KEY"):
        parser.error("GEMINI_API_KEY is missing. Add it to your environment or local .env file.")
    try:
        if args.ingest:
            run_ingestion(args.input, args.db)
        if args.query:
            run_query(args.query, args.db, visualize=not args.no_visualize)
        return 0
    except (ValueError, RuntimeError, FileNotFoundError) as exc:
        logger.error("%s", exc)
        return 1
    except Exception:
        logger.exception("Unexpected failure. Check the error above and try again.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
