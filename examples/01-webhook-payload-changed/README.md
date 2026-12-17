# Case 01: Webhook payload changed

## Symptom

New leads reach the spreadsheet, but name, email, and company are empty. The workflow execution is green, so nobody notices until sales opens the sheet.

## Root cause

The form provider changed its payload from flat fields:

```json
{"name": "Anna Berger", "email": "anna@example-agency.de"}
```

to a nested contact object:

```json
{"contact": {"full_name": "Anna Berger", "email": "anna@example-agency.de"}}
```

The old mapping still reads `body.name` and `body.email`, receives `undefined`, and writes empty strings.

## Fix

- Normalize both the old and new payload shapes.
- Trim whitespace and lowercase the email address.
- Validate name and email before writing.
- Return HTTP 422 for invalid payloads instead of silently saving empty leads.

## Files

- `broken.workflow.json`: old flat-field mapping
- `fixed.workflow.json`: alias mapping, validation, explicit error response
- `payloads.json`: old, new, and invalid payload examples

## Acceptance tests

1. Old payload still creates a complete lead.
2. New nested payload creates a complete lead.
3. Invalid email returns 422 and writes nothing.
