#!/usr/bin/env python3
"""Generate the broken/fixed n8n workflow JSON files for all examples."""

from __future__ import annotations

import json
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def node(name: str, node_type: str, position: list[int], parameters: dict, version: float = 2) -> dict:
    return {
        "parameters": parameters,
        "id": str(uuid.uuid5(uuid.NAMESPACE_URL, f"n8n-debug-examples/{name}")),
        "name": name,
        "type": node_type,
        "typeVersion": version,
        "position": position,
    }


def webhook(name: str, path: str, x: int = -520) -> dict:
    return node(
        name,
        "n8n-nodes-base.webhook",
        [x, 0],
        {"httpMethod": "POST", "path": path, "responseMode": "responseNode", "options": {}},
        2,
    )


def code(name: str, x: int, js: str, y: int = 0) -> dict:
    return node(name, "n8n-nodes-base.code", [x, y], {"jsCode": js}, 2)


def if_node(name: str, x: int, left: str, right, operator_type: str, operation: str, y: int = 0) -> dict:
    return node(
        name,
        "n8n-nodes-base.if",
        [x, y],
        {
            "conditions": {
                "options": {
                    "caseSensitive": True,
                    "leftValue": "",
                    "typeValidation": "loose",
                    "version": 2,
                },
                "conditions": [
                    {
                        "id": f"{name}-condition",
                        "leftValue": left,
                        "rightValue": right,
                        "operator": {"type": operator_type, "operation": operation},
                    }
                ],
                "combinator": "and",
            },
            "options": {},
        },
        2.2,
    )


def sheets_append(name: str, x: int, sheet: str = "Leads", y: int = 0) -> dict:
    return node(
        name,
        "n8n-nodes-base.googleSheets",
        [x, y],
        {
            "operation": "append",
            "documentId": {"__rl": True, "value": "REPLACE_WITH_GOOGLE_SHEET_ID", "mode": "id"},
            "sheetName": {"__rl": True, "value": sheet, "mode": "name"},
            "columns": {"mappingMode": "autoMapInputData", "value": {}, "schema": []},
            "options": {},
        },
        4.5,
    )


def respond(name: str, x: int, body: str, code_status: int = 200, y: int = 0) -> dict:
    return node(
        name,
        "n8n-nodes-base.respondToWebhook",
        [x, y],
        {"respondWith": "json", "responseBody": body, "options": {"responseCode": code_status}},
        1.4,
    )


def workflow(name: str, nodes: list[dict], connections: dict) -> dict:
    return {
        "name": name,
        "nodes": nodes,
        "connections": connections,
        "settings": {"timezone": "Europe/Berlin", "saveDataErrorExecution": "all"},
        "staticData": None,
        "pinData": {},
        "meta": {"templateCredsSetupCompleted": False},
    }


def connect(*pairs: tuple[str, str]) -> dict:
    connections: dict = {}
    for source, target in pairs:
        connections.setdefault(source, {"main": [[]]})["main"][0].append(
            {"node": target, "type": "main", "index": 0}
        )
    return connections


def write(case: str, filename: str, data: dict) -> None:
    path = ROOT / "examples" / case / filename
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def case_01() -> None:
    broken_js = """
const body = $input.first().json.body ?? $input.first().json;
return [{ json: {
  name: body.name ?? '',
  email: body.email ?? '',
  company: body.company ?? ''
}}];
""".strip()
    fixed_js = """
const body = $input.first().json.body ?? $input.first().json;
const contact = body.contact ?? {};
const lead = {
  name: String(body.name ?? contact.full_name ?? '').trim(),
  email: String(body.email ?? contact.email ?? '').trim().toLowerCase(),
  company: String(body.company ?? contact.company ?? '').trim()
};
const valid = Boolean(lead.name && /^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$/.test(lead.email));
return [{ json: { ...lead, valid } }];
""".strip()

    write(
        "01-webhook-payload-changed",
        "broken.workflow.json",
        workflow(
            "01 Broken - webhook payload changed",
            [
                webhook("Lead Webhook", "debug-case-01-broken"),
                code("Map Old Fields", -280, broken_js),
                sheets_append("Append Lead", -40),
                respond("Respond OK", 200, "={{ JSON.stringify({ ok: true }) }}"),
            ],
            connect(
                ("Lead Webhook", "Map Old Fields"),
                ("Map Old Fields", "Append Lead"),
                ("Append Lead", "Respond OK"),
            ),
        ),
    )

    connections = connect(
        ("Lead Webhook", "Normalize and Validate"),
        ("Normalize and Validate", "Valid Lead?"),
        ("Append Lead", "Respond OK"),
    )
    connections["Valid Lead?"] = {
        "main": [
            [{"node": "Append Lead", "type": "main", "index": 0}],
            [{"node": "Respond Invalid", "type": "main", "index": 0}],
        ]
    }
    write(
        "01-webhook-payload-changed",
        "fixed.workflow.json",
        workflow(
            "01 Fixed - webhook payload changed",
            [
                webhook("Lead Webhook", "debug-case-01-fixed"),
                code("Normalize and Validate", -280, fixed_js),
                if_node("Valid Lead?", -40, "={{ $json.valid }}", True, "boolean", "equals"),
                sheets_append("Append Lead", 200, y=-120),
                respond("Respond OK", 440, "={{ JSON.stringify({ ok: true }) }}", y=-120),
                respond(
                    "Respond Invalid",
                    200,
                    "={{ JSON.stringify({ ok: false, error: 'name and valid email required' }) }}",
                    422,
                    y=140,
                ),
            ],
            connections,
        ),
    )


def case_02() -> None:
    key_js = """
const body = $input.first().json.body ?? $input.first().json;
const crypto = require('crypto');
const email = String(body.email ?? '').trim().toLowerCase();
const message = String(body.message ?? '').trim().toLowerCase();
const idempotency_key = crypto.createHash('sha256').update(`${email}|${message}`).digest('hex').slice(0, 16);
return [{ json: { ...body, email, idempotency_key } }];
""".strip()
    duplicate_js = """
const lead = $('Create Idempotency Key').first().json;
const rows = $input.all().map(item => item.json);
const duplicate = rows.some(row => row.idempotency_key === lead.idempotency_key);
return [{ json: { ...lead, duplicate } }];
""".strip()

    write(
        "02-duplicate-leads",
        "broken.workflow.json",
        workflow(
            "02 Broken - duplicate leads",
            [
                webhook("Lead Webhook", "debug-case-02-broken"),
                sheets_append("Append Every Retry", -280),
                respond("Respond OK", -40, "={{ JSON.stringify({ ok: true }) }}"),
            ],
            connect(("Lead Webhook", "Append Every Retry"), ("Append Every Retry", "Respond OK")),
        ),
    )

    read_existing = node(
        "Read Existing Leads",
        "n8n-nodes-base.googleSheets",
        [-40, 0],
        {
            "operation": "getAll",
            "documentId": {"__rl": True, "value": "REPLACE_WITH_GOOGLE_SHEET_ID", "mode": "id"},
            "sheetName": {"__rl": True, "value": "Leads", "mode": "name"},
            "options": {},
        },
        4.5,
    )
    connections = connect(
        ("Lead Webhook", "Create Idempotency Key"),
        ("Create Idempotency Key", "Read Existing Leads"),
        ("Read Existing Leads", "Check Duplicate"),
        ("Check Duplicate", "Duplicate?"),
        ("Append Lead Once", "Respond Created"),
    )
    connections["Duplicate?"] = {
        "main": [
            [{"node": "Respond Duplicate", "type": "main", "index": 0}],
            [{"node": "Append Lead Once", "type": "main", "index": 0}],
        ]
    }
    write(
        "02-duplicate-leads",
        "fixed.workflow.json",
        workflow(
            "02 Fixed - duplicate leads",
            [
                webhook("Lead Webhook", "debug-case-02-fixed"),
                code("Create Idempotency Key", -280, key_js),
                read_existing,
                code("Check Duplicate", 200, duplicate_js),
                if_node("Duplicate?", 440, "={{ $json.duplicate }}", True, "boolean", "equals"),
                respond(
                    "Respond Duplicate",
                    680,
                    "={{ JSON.stringify({ ok: true, duplicate: true }) }}",
                    y=-120,
                ),
                sheets_append("Append Lead Once", 680, y=140),
                respond("Respond Created", 920, "={{ JSON.stringify({ ok: true, duplicate: false }) }}", y=140),
            ],
            connections,
        ),
    )


def case_03() -> None:
    companies_js = """
const companies = [
  { name: 'Nordwind Logistics', domain: 'nordwind-logistics.example' },
  { name: 'Nordwind Consulting', domain: 'nordwind-consulting.example' }
];
""".strip()
    broken_js = f"""
const body = $input.first().json.body ?? $input.first().json;
{companies_js}
const domain = String(body.email ?? '').split('@')[1]?.toLowerCase() ?? '';
const token = domain.split('.')[0].split('-')[0];
const company = companies.find(item => item.domain.startsWith(token)) ?? null;
return [{{ json: {{ ...body, matched_company: company?.name ?? '', status: company ? 'matched' : 'review' }} }}];
""".strip()
    fixed_js = f"""
const body = $input.first().json.body ?? $input.first().json;
{companies_js}
const domain = String(body.email ?? '').split('@')[1]?.toLowerCase() ?? '';
const exact = companies.filter(item => item.domain === domain);
const matched = exact.length === 1;
return [{{ json: {{
  ...body,
  matched_company: matched ? exact[0].name : '',
  status: matched ? 'matched' : 'review',
  confidence: matched ? 1 : 0
}} }}];
""".strip()

    write(
        "03-wrong-company-match",
        "broken.workflow.json",
        workflow(
            "03 Broken - wrong company match",
            [
                webhook("Lead Webhook", "debug-case-03-broken"),
                code("Fuzzy Match Company", -280, broken_js),
                sheets_append("Save Matched Lead", -40, "CRM Leads"),
                respond("Respond OK", 200, "={{ JSON.stringify({ ok: true }) }}"),
            ],
            connect(
                ("Lead Webhook", "Fuzzy Match Company"),
                ("Fuzzy Match Company", "Save Matched Lead"),
                ("Save Matched Lead", "Respond OK"),
            ),
        ),
    )

    connections = connect(
        ("Lead Webhook", "Exact Match Company"),
        ("Exact Match Company", "Matched?"),
        ("Save Matched Lead", "Respond Matched"),
        ("Save Review Lead", "Respond Review"),
    )
    connections["Matched?"] = {
        "main": [
            [{"node": "Save Matched Lead", "type": "main", "index": 0}],
            [{"node": "Save Review Lead", "type": "main", "index": 0}],
        ]
    }
    write(
        "03-wrong-company-match",
        "fixed.workflow.json",
        workflow(
            "03 Fixed - wrong company match",
            [
                webhook("Lead Webhook", "debug-case-03-fixed"),
                code("Exact Match Company", -280, fixed_js),
                if_node("Matched?", -40, "={{ $json.status }}", "matched", "string", "equals"),
                sheets_append("Save Matched Lead", 200, "CRM Leads", y=-120),
                respond("Respond Matched", 440, "={{ JSON.stringify({ ok: true, status: 'matched' }) }}", y=-120),
                sheets_append("Save Review Lead", 200, "Review Queue", y=140),
                respond("Respond Review", 440, "={{ JSON.stringify({ ok: true, status: 'review' }) }}", y=140),
            ],
            connections,
        ),
    )


def case_04() -> None:
    schedule = node(
        "Daily Schedule",
        "n8n-nodes-base.scheduleTrigger",
        [-760, 0],
        {"rule": {"interval": [{"field": "days", "daysInterval": 1}]}},
        1.2,
    )
    broken_http = node(
        "Fetch First Page Only",
        "n8n-nodes-base.httpRequest",
        [-520, 0],
        {
            "method": "GET",
            "url": "https://api.example.com/leads?limit=100",
            "authentication": "none",
            "options": {"timeout": 30000},
        },
        4.2,
    )
    fixed_http = node(
        "Fetch All Pages With Retry",
        "n8n-nodes-base.httpRequest",
        [-520, 0],
        {
            "method": "GET",
            "url": "https://api.example.com/leads?limit=100",
            "authentication": "none",
            "options": {
                "timeout": 30000,
                "pagination": {
                    "pagination": {
                        "parameters": {
                            "parameters": [
                                {
                                    "type": "query",
                                    "name": "cursor",
                                    "value": "={{ $response.body.next_cursor }}",
                                }
                            ]
                        },
                        "paginationCompleteWhen": "other",
                        "completeExpression": "={{ !$response.body.next_cursor }}",
                        "limitPagesFetched": False,
                        "requestInterval": 1000,
                    }
                },
            },
        },
        4.2,
    )
    fixed_http["retryOnFail"] = True
    fixed_http["maxTries"] = 4
    fixed_http["waitBetweenTries"] = 5000
    fixed_http["onError"] = "continueErrorOutput"

    checkpoint_js = """
const pages = $input.all().map(item => item.json);
const items = pages.flatMap(page => page.items ?? []);
return [{ json: {
  imported_count: items.length,
  last_cursor: pages.at(-1)?.next_cursor ?? null,
  completed_at: new Date().toISOString(),
  items
}}];
""".strip()
    alert = node(
        "Send Error Alert",
        "n8n-nodes-base.slack",
        [-40, 180],
        {
            "resource": "message",
            "operation": "post",
            "channel": "#automation-alerts",
            "text": "Lead import failed after retries. Check the n8n execution and API status.",
            "otherOptions": {},
        },
        2.3,
    )

    write(
        "04-pagination-rate-limit",
        "broken.workflow.json",
        workflow(
            "04 Broken - pagination and rate limit",
            [schedule, broken_http, sheets_append("Append First Page", -280, "Imported Leads")],
            connect(("Daily Schedule", "Fetch First Page Only"), ("Fetch First Page Only", "Append First Page")),
        ),
    )

    connections = connect(
        ("Daily Schedule", "Fetch All Pages With Retry"),
        ("Build Checkpoint", "Append Imported Leads"),
    )
    connections["Fetch All Pages With Retry"] = {
        "main": [
            [{"node": "Build Checkpoint", "type": "main", "index": 0}],
            [{"node": "Send Error Alert", "type": "main", "index": 0}],
        ]
    }
    write(
        "04-pagination-rate-limit",
        "fixed.workflow.json",
        workflow(
            "04 Fixed - pagination and rate limit",
            [
                schedule,
                fixed_http,
                code("Build Checkpoint", -280, checkpoint_js, y=-100),
                sheets_append("Append Imported Leads", -40, "Imported Leads", y=-100),
                alert,
            ],
            connections,
        ),
    )


def main() -> None:
    case_01()
    case_02()
    case_03()
    case_04()
    print("Generated 8 workflow files")


if __name__ == "__main__":
    main()
