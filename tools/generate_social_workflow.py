#!/usr/bin/env python3
"""Generate the social content pipeline n8n workflow skeleton."""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from generate_workflows import code, connect, node, sheets_append, webhook, workflow  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
PLATFORMS = [
    "instagram", "facebook", "threads", "whatsapp", "messenger", "tiktok",
    "youtube", "linkedin", "x", "pinterest", "reddit", "telegram", "discord",
    "slack", "bluesky", "mastodon", "twitch", "snapchat",
]


def http(name: str, x: int, url: str, y: int = 0) -> dict:
    return node(
        name,
        "n8n-nodes-base.httpRequest",
        [x, y],
        {
            "method": "POST",
            "url": url,
            "authentication": "none",
            "sendBody": True,
            "contentType": "json",
            "specifyBody": "json",
            "jsonBody": "={{ JSON.stringify($json) }}",
            "options": {"timeout": 60000},
        },
        4.2,
    )


def wait_node(name: str, x: int) -> dict:
    return node(
        name,
        "n8n-nodes-base.wait",
        [x, 0],
        {"resume": "webhook", "options": {"webhookSuffix": name.lower().replace(" ", "-")}},
        1.1,
    )


def main() -> None:
    normalize_js = """
const body = $input.first().json.body ?? $input.first().json;
return [{ json: {
  campaign_id: body.campaign_id ?? `cmp_${Date.now()}`,
  source: body.source ?? 'web_form',
  topic: String(body.topic ?? '').trim(),
  audience: body.audience ?? '',
  goal: body.goal ?? 'awareness',
  language: body.language ?? 'de',
  tone: body.tone ?? 'direct_expert',
  platforms: body.platforms ?? []
}}];
""".strip()
    score_js = """
const idea = $input.first().json;
const relevance = idea.relevance ?? 8;
const timeliness = idea.timeliness ?? 7;
const audienceFit = idea.audience_fit ?? 8;
const effort = idea.effort ?? 4;
const score = relevance * 3 + timeliness * 2 + audienceFit * 3 + (10 - effort) * 2;
return [{ json: { ...idea, score, status: score >= 60 ? 'selected' : 'review' } }];
""".strip()
    llm_router_js = """
const choice = $input.first().json;
const providers = {
  openai: 'https://api.openai.com/v1/responses',
  anthropic: 'https://api.anthropic.com/v1/messages',
  gemini: 'https://generativelanguage.googleapis.com/v1beta/models',
  ollama: 'http://localhost:11434/api/generate'
};
const provider = String(choice.llm_provider ?? 'openai').toLowerCase();
if (!providers[provider]) throw new Error(`Unsupported LLM provider: ${provider}`);
return [{ json: {
  ...choice,
  llm_provider: provider,
  llm_profile: choice.llm_profile ?? 'balanced',
  llm_endpoint: providers[provider],
  prompt_version: 'social-v1'
}}];
""".strip()
    variants_js = f"""
const generated = $input.first().json;
const platforms = generated.platforms?.length ? generated.platforms : {json.dumps(PLATFORMS)};
return platforms.map(platform => ({{ json: {{
  campaign_id: generated.campaign_id,
  platform,
  variant_version: generated.variant_version ?? 1,
  idempotency_key: `${{generated.campaign_id}}:${{platform}}:v${{generated.variant_version ?? 1}}`,
  text: generated.generated_text ?? '',
  media_brief: generated.media_brief ?? '',
  status: 'awaiting_approval'
}} }}));
""".strip()
    approval_js = """
const decision = $input.first().json;
const allowed = ['approve', 'edit', 'regenerate', 'schedule', 'reject'];
if (!allowed.includes(decision.action)) throw new Error(`Unsupported approval action: ${decision.action}`);
return [{ json: { ...decision, approved: ['approve', 'schedule'].includes(decision.action) } }];
""".strip()

    nodes = [
        webhook("Idea Intake", "social-content-intake", -1500),
        code("Normalize Idea", -1260, normalize_js),
        code("Score and Deduplicate", -1020, score_js),
        http("Ask User in Slack WhatsApp Telegram", -780, "https://example.com/approval-gateway/request"),
        wait_node("Wait for User LLM Choice", -540),
        code("LLM Router User Choice", -300, llm_router_js),
        http("Generate With Selected LLM", -60, "={{ $json.llm_endpoint }}"),
        code("Create Platform Variants", 180, variants_js),
        http("Send Preview for Approval", 420, "https://example.com/approval-gateway/preview"),
        wait_node("Wait for Human Approval", 660),
        code("Validate Approval Decision", 900, approval_js),
        http("Publish via Platform Adapter", 1140, "https://example.com/social-adapters/publish"),
        sheets_append("Log Publish Results", 1380, "Publish Jobs"),
        http("Notify Slack and WhatsApp", 1620, "https://example.com/approval-gateway/notify"),
    ]
    connections = connect(
        ("Idea Intake", "Normalize Idea"),
        ("Normalize Idea", "Score and Deduplicate"),
        ("Score and Deduplicate", "Ask User in Slack WhatsApp Telegram"),
        ("Ask User in Slack WhatsApp Telegram", "Wait for User LLM Choice"),
        ("Wait for User LLM Choice", "LLM Router User Choice"),
        ("LLM Router User Choice", "Generate With Selected LLM"),
        ("Generate With Selected LLM", "Create Platform Variants"),
        ("Create Platform Variants", "Send Preview for Approval"),
        ("Send Preview for Approval", "Wait for Human Approval"),
        ("Wait for Human Approval", "Validate Approval Decision"),
        ("Validate Approval Decision", "Publish via Platform Adapter"),
        ("Publish via Platform Adapter", "Log Publish Results"),
        ("Log Publish Results", "Notify Slack and WhatsApp"),
    )
    data = workflow("05 Social content pipeline with LLM choice and approval", nodes, connections)
    path = ROOT / "examples" / "05-social-content-pipeline" / "social-content-pipeline.workflow.json"
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Generated {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
