# Agensi marketplace listing — submission draft

## Name
Support Ticket Triage Analyst

## Summary
Triage support tickets, spot urgent customer issues and reveal the complaint themes your team should address first.

## Description
Stop manually sorting every support message. Upload a readable support-ticket export and get a clear view of the issues customers report, the cases that may need urgent attention, and the recurring problems affecting customer experience.

### What buyers get
- **Consistent ticket categories:** See whether customers are contacting you about billing, account access, technical issues, outages, delivery, refunds or product feedback.
- **Severity and urgency flags:** Identify cases that may need prompt human review, with the ticket evidence behind each flag.
- **Customer sentiment:** Understand where feedback is positive, neutral or negative.
- **Recurring complaint themes:** Find repeated issues and product pain points across the ticket set.
- **A practical triage report:** Get priority tickets, category breakdowns, supporting examples and recommended review order.

### Example use cases
- Prioritize a backlog of customer support tickets.
- Find urgent account, payment or outage complaints.
- Understand the most common reasons customers contact support.
- Prepare a concise weekly support-team review.

### Requirements
A connected Agensi agent and readable CSV, JSON, TXT or Markdown support-ticket data. A CSV should include a ticket ID and message/description field where possible. PDFs and scanned images should be exported to readable text or CSV first. No separate Gemini API key or installation is required for this marketplace skill.

### Limitations
Severity, urgency and sentiment are model-assisted estimates and should be checked by a human before action. This skill analyzes ticket data; it does not update a ticketing platform or provide persistent database storage or a hosted dashboard.

## Tags
customer-support, support-ticket-triage, ticket-classification, sentiment-analysis, customer-feedback, issue-prioritization, complaint-analysis, support-operations

## Pricing recommendation
Recommended launch price: US$5 one-time. A free launch is an alternative if the priority is adoption and feedback rather than revenue. Confirm the current marketplace payout requirements before choosing a paid listing.

## Submission checklist
- Upload the ZIP built by scripts/build_agensi_zip.py.
- Confirm the listing name is available in Creator Studio.
- Use the buyer-focused summary and features above.
- Do not include website or GitHub links in buyer-facing listing text.
