# Agensi marketplace listing — submission draft

## Name
Support Ticket & Document Analyst

## Summary
Turn support tickets and business documents into structured insights, trend summaries and clear reports.

## Description
Make sense of customer-support tickets, product feedback and operational notes without manually reading every record. Support Ticket & Document Analyst reviews accessible text, CSV and JSON documents, extracts consistent categories, severity, sentiment and key amounts, then highlights recurring complaints and emerging issues.

### What it does
- Classifies support issues into consistent categories.
- Estimates severity and sentiment, with evidence from the source text.
- Finds recurring complaint themes and high-priority issues.
- Summarizes trends by category, severity and time period.
- Produces clear tables and charts when the connected agent supports them.
- Reports missing, unreadable and excluded records instead of hiding gaps.

### Example use cases
- Analyze a customer-support ticket export.
- Find the most common reasons customers contact support.
- Identify high-severity issues with negative sentiment.
- Summarize product feedback and recurring feature requests.
- Prepare an operations or support-team briefing from text records.

### Requirements
A connected Agensi agent and readable text, CSV or JSON files. PDF and scanned-image files should be exported to text or CSV before use. No separate Gemini API key, installation or external account is required by this marketplace skill.

### Limitations
Classifications and sentiment are model estimates, not verified facts. The skill does not promise a persistent database or a hosted dashboard. The agent reports only the records and files it can actually access.

## Tags
document-analysis, customer-support, sentiment-analysis, data-analysis, business-intelligence, support-tickets, feedback-analysis, reporting

## Pricing recommendation
**Recommended launch price: US$5 one-time.** This is the minimum level that permits card or balance payment under Agensi's published pricing rules. The creator receives 70% of the net sale price (excluding applicable taxes). No subscription is recommended for this first release. If the creator's priority is adoption and feedback rather than revenue, a free launch is also available and does not require payout setup. A later change from free to paid means existing free users must buy to continue using the skill.

## Listing checklist
- Upload the ZIP built by scripts/build_agensi_zip.py.
- Confirm the listing name is available and not confusingly similar to an existing listing.
- Set the price to US$5 one-time (or Free for a feedback-first launch).
- No Agensi tools are currently required by this skill; do not add unrelated tools merely for ranking.
- Add no website or GitHub links to buyer-facing listing text.
