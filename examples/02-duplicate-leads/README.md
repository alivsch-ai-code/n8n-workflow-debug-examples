# Case 02: Duplicate leads from webhook retries

## Symptom

The same inquiry appears two or three times in the CRM. Sales contacts the lead twice, and reporting overstates demand.

## Root cause

Webhook senders retry when they do not receive a fast acknowledgement. The broken workflow appends every delivery without checking whether the same lead was already inserted.

## Fix

- Build a stable idempotency key from normalized email and message.
- Read existing keys before inserting.
- Return `duplicate: true` for a retry instead of creating another record.
- In a real CRM, enforce the same key with a unique database constraint where possible.

## Files

- `broken.workflow.json`: appends every webhook delivery
- `fixed.workflow.json`: idempotency key plus duplicate check
- `payloads.json`: original delivery and retry

## Acceptance tests

1. First delivery creates one lead.
2. Identical retry creates no second lead.
3. Same email with a different message is treated as a new inquiry.
