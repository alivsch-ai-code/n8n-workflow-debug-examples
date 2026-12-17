# n8n Workflow Debug Examples

Four reproducible examples of automation failures that look harmless in a workflow editor but lose or corrupt business data in production, plus a flagship social-content pipeline with user-selected LLM generation, human approval, and platform adapters.

Each case includes:

- a **broken n8n workflow** (`broken.workflow.json`)
- a **fixed n8n workflow** (`fixed.workflow.json`)
- synthetic sample payloads (`payloads.json`)
- a short case study: symptom, root cause, fix, and acceptance tests
- Python reference logic and automated tests that prove the broken and fixed behavior without API keys

> All names, companies, email addresses, and payloads are synthetic. No customer data is included.

## Cases

| Case | Failure | Business impact | Fix |
|---|---|---|---|
| [01 Webhook payload changed](examples/01-webhook-payload-changed/README.md) | Form provider changed field names | Leads arrive with empty name/email | Alias mapping, validation, explicit 422 response |
| [02 Duplicate leads](examples/02-duplicate-leads/README.md) | Webhook retries create duplicate CRM records | Sales works the same lead twice | Idempotency key and duplicate check before insert |
| [03 Wrong company match](examples/03-wrong-company-match/README.md) | Fuzzy matching assigns a lead to a similar company | Wrong account owner and polluted CRM data | Exact domain match, confidence threshold, review queue |
| [04 Pagination and rate limits](examples/04-pagination-rate-limit/README.md) | Only page 1 is imported; 429 responses are ignored | Silent data loss | Cursor pagination, retry with backoff, checkpoint and error alert |
| [05 Social content pipeline](examples/05-social-content-pipeline/README.md) | Content, approvals, publishing, and replies are scattered across tools | Slow production and inconsistent communication | Idea scoring, LLM choice, human approval, platform adapters, interaction inbox, analytics |

## Run the tests

Requirements: Python 3.11+

```bash
python3 -m unittest discover -s tests -v
python3 scripts/validate_workflows.py
```

The tests demonstrate the failure and the fix for every case. The validator checks that every workflow JSON file parses and that all connection targets exist.

## Import into n8n

1. Open n8n and choose **Workflows → Import from File**.
2. Import a `broken.workflow.json` or `fixed.workflow.json` file.
3. Replace placeholder credentials and destination IDs with your own test accounts.
4. Send the matching payload from `payloads.json` to the test webhook.
5. Compare the result with the acceptance criteria in the case README.

Do not connect these examples to production customer data without reviewing credentials, retention, and data-processing requirements.

## What this demonstrates

- Webhook and API debugging
- Payload normalization and schema validation
- Idempotency and duplicate prevention
- Deterministic matching instead of unsafe fuzzy logic
- Pagination, retry, and silent-failure prevention
- Acceptance tests before handover

## Showcase website

Open [`site/index.html`](site/index.html) for a customer-facing presentation of
the debug examples, the social-content pipeline, the platform matrix, user
interaction, technical architecture, packages, and honest limitations.

## Service offer

A concise Fiverr/Upwork offer based on these examples is in [`docs/service-offer.md`](docs/service-offer.md).
