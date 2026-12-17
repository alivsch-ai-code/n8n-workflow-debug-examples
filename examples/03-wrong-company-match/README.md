# Case 03: Lead assigned to the wrong company

## Symptom

A lead from `nordwind-consulting.example` is assigned to **Nordwind Logistics** instead of **Nordwind Consulting**.

## Root cause

The broken workflow extracts the first domain token (`nordwind`) and picks the first company whose domain starts with that token. Similar company names make the match look plausible while being wrong.

## Fix

- Match the complete email domain exactly.
- Require exactly one exact match.
- Send unknown or ambiguous domains to a review queue.
- Never let a fuzzy guess write directly into the CRM.

## Files

- `broken.workflow.json`: prefix/fuzzy company matching
- `fixed.workflow.json`: exact domain match plus review queue
- `payloads.json`: consulting, logistics, and unknown-domain leads

## Acceptance tests

1. Consulting domain matches Nordwind Consulting.
2. Logistics domain matches Nordwind Logistics.
3. Unknown domain goes to review with no company assigned.
