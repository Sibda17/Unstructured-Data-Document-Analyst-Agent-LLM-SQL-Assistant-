"""CLI entry point for document ingestion and analysis."""
import argparse
import json
import os
from pathlib import Path
from dotenv import load_dotenv
from src.db_manager import DatabaseManager
from src.extractor import ExtractorPipeline
from src.text_to_sql import TextToSQLEngine
from src.visualizer import auto_visualize


def load_documents(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, list) or not all(isinstance(x, dict) for x in data):
        raise ValueError("Input JSON must be a list of document objects.")
    return data


def main():
    load_dotenv()
    parser = argparse.ArgumentParser(description="Document Analyst Agent")
    parser.add_argument("--input", type=Path, default=Path("data/raw_documents.json"))
    parser.add_argument("--db", default="data/processed_database.db")
    parser.add_argument("--ingest", action="store_true")
    parser.add_argument("--query", help="Natural-language question about ingested documents")
    parser.add_argument("--no-visualize", action="store_true")
    args = parser.parse_args()
    if not os.getenv("GEMINI_API_KEY"):
        parser.error("Set GEMINI_API_KEY in the environment or .env file.")
    if args.ingest:
        documents = load_documents(args.input)
        records = ExtractorPipeline().batch_extract(documents)
        if documents and not records:
            raise RuntimeError("No documents extracted successfully; database was not changed.")
        count = DatabaseManager(args.db).insert_records(records)
        print(f"Ingested or updated {count} document(s).")
    if args.query:
        db = DatabaseManager(args.db)
        sql = TextToSQLEngine().generate_sql(args.query)
        print("Generated read-only SQL:")
        print(sql)
        results = db.execute_query(sql)
        if results.empty:
            print("No rows returned.")
        else:
            print(results.to_string(index=False))
            if not args.no_visualize:
                auto_visualize(results, query_title=args.query)
    if not args.ingest and not args.query:
        parser.print_help()


if __name__ == "__main__":
    main()
