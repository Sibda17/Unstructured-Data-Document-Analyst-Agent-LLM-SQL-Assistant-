# Document Analyst Agent

A Python reference application that extracts structured information from unstructured support tickets and documents, stores it in SQLite, answers natural-language questions with read-only SQL, and visualizes suitable results.

## Two deliverables

1. **Standalone Python application:** uses Google Gemini for extraction and SQL generation. It requires a Gemini API key, Python 3.10+, and the dependencies in requirements.txt.
2. **Agensi marketplace skill:** a focused support-ticket triage workflow in the root SKILL.md, supported by category guidance, worked examples, a sample CSV and a sample report. It uses the buyer's connected agent model and accessible file/data-analysis capabilities; it does not ask buyers for a Gemini API key or install the multi-file Python application.

The Agensi ZIP contains only text-based skill instructions and reference files. Agensi delivers text files to the buyer's agent and runs bundled scripts in isolated temporary files, so the multi-module Python application is not bundled as a runnable marketplace dependency.

## Standalone app quick start
```bash
python -m venv .venv
# Windows PowerShell:
.venv\\Scripts\\Activate.ps1
# macOS/Linux:
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Copy .env.example to .env and set GEMINI_API_KEY. Do not commit .env or share the key.

The default input file is data/raw_documents.json, a JSON array of objects containing doc_id, text and optionally timestamp.

Ingest:
```bash
python main.py --ingest --input data/raw_documents.json
```

Ask a question:
```bash
python main.py --query "Count tickets by category" --no-visualize
python main.py --query "Average sentiment by category"
```

Run offline tests:
```bash
python -m unittest discover -s tests -v
```

Optional live Gemini smoke test (uses your API quota):
```bash
RUN_GEMINI_INTEGRATION=1 python -m unittest discover -s tests -p "test_gemini_live.py" -v
```

Build and validate the Agensi ZIP:
```bash
python scripts/build_agensi_zip.py
```

## Data and security
- The standalone application sends document text to Google's Gemini API for extraction. Do not process confidential or personal data unless you have permission and an appropriate data-handling basis.
- Model-generated classifications and summaries may be wrong; review important outputs against source documents.
- SQL is model-generated and untrusted. The application restricts execution to read-only queries.
- Store API keys in environment variables or an untracked .env file. Never commit credentials or customer documents.

## Project layout
- main.py: command-line orchestration
- src/extractor.py: Gemini structured extraction
- src/db_manager.py: SQLite persistence and guarded query execution
- src/text_to_sql.py: natural-language SQL generation
- src/visualizer.py: chart selection and rendering
- tests/: offline and optional live integration tests
- SKILL.md: Agensi marketplace agent instructions
- reference_categories.md: triage category and severity definitions
- examples.md: worked input-to-output examples
- sample_tickets.csv: clearly labelled demonstration dataset
- sample_output.md: example buyer-facing report
- scripts/build_agensi_zip.py: package builder and validator
- AGENSI_LISTING.md: submission copy and pricing recommendation
- LICENSING_REVIEW.md: rights and licence checklist

## Licence
No open-source licence has been declared. See LICENSING_REVIEW.md before publication.
