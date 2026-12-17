# Agensi marketplace listing draft

## Name
Document Analyst Agent

## Short description
Turn support tickets and business documents into structured insights, searchable SQLite data, and clear charts using natural-language questions.

## Full description
Document Analyst Agent helps teams make sense of unstructured support tickets, feedback, and operational documents. It extracts categories, issue severity, sentiment, mentioned prices, timestamps, and concise summaries using Google Gemini. It stores validated records in SQLite, lets users ask questions in plain English, and produces charts for suitable aggregate results.

### What it can do
- Extract structured metadata from batches of text documents.
- Preserve source document IDs and timestamps.
- Summarize ticket volume by category and severity.
- Explore sentiment and explicitly mentioned amounts.
- Answer natural-language questions using guarded, read-only SQL.
- Visualize suitable aggregations and fall back to tables when charts would mislead.

### Example use cases
- Support teams reviewing recurring customer complaints.
- Operations teams exploring issue severity and volume.
- Product teams reviewing feedback themes and sentiment.
- Small businesses turning exported text tickets into a basic analysis dataset.

### Requirements and data handling
The skill requires Python execution, local file access, and a Google Gemini API key for the reference implementation. Document text is sent to Google Gemini for extraction. Users should not submit confidential, regulated, or personal data unless they have permission and have reviewed the provider's data-handling terms. Model-generated classifications and summaries may be inaccurate and should be checked against source documents.

## Suggested tags
document-analysis, data-analysis, customer-support, sentiment-analysis, sqlite, business-intelligence, gemini, reporting, text-extraction

## Suggested price
Launch free initially for discovery and feedback. After collecting usage feedback and confirming reliability, test a low introductory paid price such as US$5 per use/license if Agensi's pricing model supports it. Do not promise outcomes or imply enterprise-grade compliance.

## Positioning
A lightweight document-to-insights assistant for small support and operations datasets. Do not describe it as a full BI platform, autonomous enterprise data warehouse, or secure compliance product.
