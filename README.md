# Unstructured Data & Document Analyst Agent (LLM + SQL Assistant)

An end-to-end intelligent data engineering pipeline that ingests unstructured documents/logs, uses Google Gemini structured output mode to extract normalized metadata, stores it in an automated SQLite database, and provides a natural-language "Chat with Your Data" interface with automated visualization.

---

## Architecture Diagram

```text
  ┌─────────────────────────┐
  │  Unstructured Documents │ (Raw JSON / Logs / Support Tickets)
  └────────────┬────────────┘
               │
               ▼
  ┌─────────────────────────┐
  │  LLM Extractor Engine   │ (Gemini + Pydantic Schema Enforcement)
  └────────────┬────────────┘
               │
               ▼
  ┌─────────────────────────┐
  │   SQLite Relational DB  │ (Automated Table Creation & Bulk Load)
  └────────────┬────────────┘
               │
        ┌──────┴───────────────────────────┐
        ▼                                  ▼
┌───────────────┐                  ┌──────────────────────────────┐
│  Text-to-SQL  │                  │ Visuals & Insight Engine     │
│  Query Engine │ ───────────────► │ (Matplotlib / Seaborn Plots) │
└───────────────┘                  └──────────────────────────────┘
