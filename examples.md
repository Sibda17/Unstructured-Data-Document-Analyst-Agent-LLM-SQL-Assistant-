# Worked examples

These examples show how the triage rules should be applied. They are illustrative, not real customer records.

## Example 1 — Input

```csv
ticket_id,message,created_at
T-1001,"I was charged twice for the same order. Please reverse the extra payment.",2026-11-02
T-1002,"I cannot log in after resetting my password. The reset link keeps saying expired.",2026-11-02
T-1003,"The dashboard has been unavailable for our whole team since this morning.",2026-11-03
T-1004,"It would be helpful if the app had dark mode.",2026-11-03
T-1005,"Someone changed my account email and I did not request it.",2026-11-03
```

## Example 1 — Expected triage rows

| Ticket | Category | Severity | Sentiment | Urgency | Reason |
|---|---|---|---|---|---|
| T-1001 | Billing & Payments | High | Negative | Needs review | Duplicate charge is explicit; amount and whether harm is ongoing are unknown. |
| T-1002 | Account & Access | Medium | Negative | No | Login is blocked, but no security compromise is indicated. |
| T-1003 | Service Outage | High | Negative | Yes | Whole-team impact and current unavailability are stated. |
| T-1004 | Product Feedback | Low | Positive | No | Feature suggestion with no service failure. |
| T-1005 | Account & Access | Critical | Very negative | Yes | Unrequested account email change may indicate account compromise; immediate human review is warranted. |

## Example 1 — Expected summary

- 5 tickets reviewed; none excluded.
- 2 tickets need prompt attention: T-1003 and T-1005.
- Account & Access appears in 2 of 5 tickets (40%).
- One billing issue concerns a duplicate charge; confirm transaction details before deciding the remedy.
- The sample is too small to infer long-term support trends.

## Example 2 — Ambiguous ticket

Input: "This is ridiculous. It still doesn't work."

Expected handling:
- Category: Other (or the best category only if surrounding ticket context identifies the product issue).
- Severity: Needs review.
- Sentiment: Negative.
- Urgency: Needs review.
- Evidence: "It still doesn't work."
- Reason: The message expresses dissatisfaction but does not identify the affected feature, impact or time sensitivity. Do not invent those details.

## Example 3 — Important distinction

Input: "I am angry that the delivery arrived one day late."

A negative sentiment does not automatically mean high severity. Unless there is evidence of material harm or an ongoing time-sensitive problem, classify based on the actual delivery impact and use Low or Medium severity as appropriate.
