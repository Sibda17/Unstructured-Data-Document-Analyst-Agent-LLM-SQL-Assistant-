# Document Analyst Agent

A Python pipeline that extracts structured information from unstructured support tickets and documents, stores it in SQLite, answers natural-language questions with read-only SQL, and visualizes suitable results.

## Features
- Structured extraction using Google Gemini and Pydantic.
- SQLite persistence with safe upserts by source document ID.
- Natural-language-to-SQL using Gemini.
- Read-only SQL execution enforced by SQLite authorizer and read-only database mode.
- Simple automatic charts for supported result shapes.
- CLI entry point and unit tests.

## Requirements
- Python 3.10+
- Google Gemini API key
- Dependencies in requirements.txt

## Quick start
```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate

python -m pip install -r requirements.txt
```

Copy .env.example to .env and set GEMINI_API_KEY. Do not commit .env or share the key.

## Input format
The default input file is data/raw_documents.json. It must be a JSON array of objects containing doc_id, text, and optionally timestamp.

## Run
Ingest documents:
```bash
python main.py --ingest --input data/raw_documents.json
```

Ask a question:
```bash
python main.py --query "Count tickets by category" --no-visualize
python main.py --query "Average sentiment by category"
```

Use a separate database:
```bash
python main.py --ingest --input path/to/documents.json --db path/to/analysis.db
```

Run tests:
```bash
python -m unittest discover -s tests -v
```

## Data and security notes
- Document text is sent to Google's Gemini API for extraction. Do not process confidential or personal data unless you have permission and an appropriate data-handling basis.
- Model-generated classifications and summaries may be wrong; review important outputs against source documents.
- Natural-language SQL is model-generated and therefore untrusted. The application restricts execution to read-only queries.
- This is an analytical assistant, not a substitute for human review or professional compliance advice.
- Store API keys in environment variables or an untracked .env file. Never commit credentials or customer documents.

## Project layout
- main.py: command-line orchestration
- src/extractor.py: structured extraction
- src/db_manager.py: SQLite persistence and guarded query execution
- src/text_to_sql.py: natural-language SQL generation
- src/visualizer.py: charts
- tests/: automated tests
- SKILL.md: agent operating instructions for marketplace packaging

## Licence
No licence has been declared for this repository. All rights remain with the author unless a licence is added.
