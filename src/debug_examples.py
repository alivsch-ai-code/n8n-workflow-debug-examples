"""Deterministic reference logic for the four workflow-debug examples.

The n8n workflow JSON files show the production shape. This module proves the
underlying failure and fix with tests that need no n8n instance or API keys.
"""

from __future__ import annotations

import hashlib
import re
from typing import Any, Callable

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


# Case 01: webhook payload changed -------------------------------------------

def broken_map_lead(payload: dict[str, Any]) -> dict[str, str]:
    """Old mapping: expects flat name/email fields."""
    return {
        "name": str(payload.get("name", "")).strip(),
        "email": str(payload.get("email", "")).strip().lower(),
        "company": str(payload.get("company", "")).strip(),
    }


def fixed_map_lead(payload: dict[str, Any]) -> dict[str, str]:
    """Normalize old and new payload shapes, then validate required fields."""
    contact = payload.get("contact") if isinstance(payload.get("contact"), dict) else {}
    lead = {
        "name": str(payload.get("name") or contact.get("full_name") or "").strip(),
        "email": str(payload.get("email") or contact.get("email") or "").strip().lower(),
        "company": str(payload.get("company") or contact.get("company") or "").strip(),
    }
    if not lead["name"] or not EMAIL_RE.match(lead["email"]):
        raise ValueError("invalid lead payload: name and valid email are required")
    return lead


# Case 02: duplicate leads ----------------------------------------------------

def idempotency_key(lead: dict[str, str]) -> str:
    material = f"{lead['email'].lower()}|{lead.get('message', '').strip().lower()}"
    return hashlib.sha256(material.encode("utf-8")).hexdigest()[:16]


def broken_insert_leads(leads: list[dict[str, str]]) -> list[dict[str, str]]:
    """Broken behavior: every webhook retry becomes a new CRM record."""
    return list(leads)


def fixed_insert_leads(leads: list[dict[str, str]]) -> list[dict[str, str]]:
    """Fixed behavior: insert each idempotency key once."""
    seen: set[str] = set()
    inserted: list[dict[str, str]] = []
    for lead in leads:
        key = idempotency_key(lead)
        if key in seen:
            continue
        seen.add(key)
        inserted.append({**lead, "idempotency_key": key})
    return inserted


# Case 03: wrong company match ------------------------------------------------

def broken_match_company(email: str, companies: list[dict[str, str]]) -> dict[str, str] | None:
    """Broken behavior: first company whose domain starts with the same token."""
    domain = email.rsplit("@", 1)[-1].lower()
    token = domain.split(".")[0].split("-")[0]
    for company in companies:
        if company["domain"].lower().startswith(token):
            return company
    return None


def fixed_match_company(email: str, companies: list[dict[str, str]]) -> dict[str, Any]:
    """Fixed behavior: exact domain match or manual review, never a guess."""
    domain = email.rsplit("@", 1)[-1].lower()
    exact = [company for company in companies if company["domain"].lower() == domain]
    if len(exact) == 1:
        return {"status": "matched", "company": exact[0], "confidence": 1.0}
    return {"status": "review", "company": None, "confidence": 0.0, "domain": domain}


# Case 04: pagination and rate limits ----------------------------------------

PageFetcher = Callable[[str | None], dict[str, Any]]


def broken_fetch_all(fetch_page: PageFetcher) -> list[dict[str, Any]]:
    """Broken behavior: import page 1 and silently ignore the rest."""
    return list(fetch_page(None).get("items", []))


def fixed_fetch_all(fetch_page: PageFetcher, max_retries: int = 3) -> list[dict[str, Any]]:
    """Fixed behavior: follow cursors and retry transient 429 responses."""
    items: list[dict[str, Any]] = []
    cursor: str | None = None

    while True:
        attempts = 0
        while True:
            response = fetch_page(cursor)
            if response.get("status") != 429:
                break
            attempts += 1
            if attempts > max_retries:
                raise RuntimeError(f"rate limit persisted for cursor {cursor!r}")
            # Production code waits with exponential backoff here. The demo
            # keeps the retry state machine deterministic and instant.

        if response.get("status", 200) >= 400:
            raise RuntimeError(f"API error for cursor {cursor!r}: {response}")

        items.extend(response.get("items", []))
        cursor = response.get("next_cursor")
        if not cursor:
            return items
