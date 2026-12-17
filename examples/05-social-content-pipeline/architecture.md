# Social content pipeline architecture

## Components

```text
Slack / WhatsApp / Telegram / Web form / RSS
                    |
                    v
             Idea intake webhook
                    |
                    v
       Normalize, deduplicate, score
                    |
                    v
       User selection and LLM choice
                    |
                    v
      LLM router: OpenAI / Claude / Gemini / Ollama
                    |
                    v
       Platform variants + media briefs
                    |
                    v
       Human approval: Slack / WhatsApp / Telegram
                    |
                    v
       Publish jobs, one adapter per platform
                    |
                    v
 Comments / DMs / mentions -> classify -> draft -> approve/escalate
                    |
                    v
       Analytics, cost tracking, next idea score
```

## User interaction states

```text
captured -> scored -> selected -> generating -> preview
preview -> approved -> scheduled -> publishing -> published
preview -> edit_requested -> generating
preview -> rejected
publishing -> partially_failed -> retry_or_manual_task
published -> interaction_open -> replied_or_escalated -> closed
```

Every state change stores actor, timestamp, channel, and previous state. This
makes approvals auditable and prevents two people approving different versions.

## LLM router

The user chooses provider and profile per campaign:

| Profile | Use | Trade-off |
|---|---|---|
| Fast | Short variants, classification, reply drafts | Lowest cost and latency |
| Balanced | Normal posts and summaries | Good quality/cost ratio |
| Quality | Campaigns, articles, sensitive communication | Higher cost, slower |
| Local | Private drafts with Ollama | No external API, hardware/model limits |

The router records provider, model, prompt version, token usage, cost estimate,
and output version. A failed provider can fall back only if the user enabled
fallback; otherwise the workflow asks instead of silently changing models.

## Data model

Minimum tables or sheet tabs:

- `ideas`: source, topic, score, status, owner
- `campaigns`: goal, audience, tone, language, LLM choice
- `variants`: platform, text, media, hashtags, approval status
- `publish_jobs`: platform, scheduled time, idempotency key, attempts, result URL
- `interactions`: platform, author, message, classification, reply draft, status
- `metrics`: reach, engagement, clicks, leads, cost, measured at

Google Sheets is enough for a demo. PostgreSQL or Airtable is better once
multiple users, approvals, and publish jobs run concurrently.

## Security and privacy

- Store tokens in n8n credentials or a secret manager, never in exported JSON.
- Use customer-owned platform and LLM accounts.
- Collect only the personal data needed for the interaction.
- WhatsApp requires opt-in and approved templates outside the service window.
- Do not auto-reply to complaints, legal threats, health topics, or vulnerable
  users; escalate to a person.
- Keep an audit log of generated, approved, edited, and published versions.
- Check image, music, and video rights before publishing.

## Failure handling

- Idempotency key: `campaign_id + platform + variant_version`
- Retry only transient errors: timeout, 429, and selected 5xx responses
- Do not retry validation, permission, or policy errors
- Partial success is reported per platform, never as one vague failure
- Manual task is created when an API is unavailable or app review is missing
- Error alert goes to Slack/WhatsApp with campaign, platform, error class, and
  a link to the execution
