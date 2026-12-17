# Case 04: Pagination and rate limits cause silent data loss

## Symptom

The daily import reports success, but only the first 100 records arrive. Additional pages are missing, and occasional HTTP 429 responses make the loss inconsistent.

## Root cause

The broken workflow calls the API once and imports page 1. It never follows `next_cursor`, does not retry rate-limit responses, and sends no alert when data is incomplete.

## Fix

- Follow cursor pagination until `next_cursor` is empty.
- Retry transient failures with waiting time between attempts.
- Build a checkpoint with imported count and completion time.
- Send an alert when retries are exhausted.
- In production, persist the checkpoint so a restart can resume safely.

## Files

- `broken.workflow.json`: first page only
- `fixed.workflow.json`: pagination, retry, checkpoint, error alert
- `payloads.json`: synthetic API pages including a 429 response

## Acceptance tests

1. Records from all pages are imported exactly once.
2. A single 429 response is retried and does not lose the page.
3. Persistent API failure sends an alert instead of reporting success.
