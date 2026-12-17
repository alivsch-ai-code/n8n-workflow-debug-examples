import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from debug_examples import (  # noqa: E402
    broken_fetch_all,
    broken_insert_leads,
    broken_map_lead,
    broken_match_company,
    fixed_fetch_all,
    fixed_insert_leads,
    fixed_map_lead,
    fixed_match_company,
)


class WebhookPayloadChangedTest(unittest.TestCase):
    def test_broken_mapping_loses_new_payload_fields(self):
        payload = {
            "contact": {
                "full_name": "Anna Berger",
                "email": "ANNA@example-agency.de",
                "company": "Example Agency GmbH",
            }
        }
        self.assertEqual(broken_map_lead(payload), {"name": "", "email": "", "company": ""})

    def test_fixed_mapping_normalizes_new_payload(self):
        payload = {
            "contact": {
                "full_name": "Anna Berger",
                "email": "ANNA@example-agency.de",
                "company": "Example Agency GmbH",
            }
        }
        self.assertEqual(
            fixed_map_lead(payload),
            {
                "name": "Anna Berger",
                "email": "anna@example-agency.de",
                "company": "Example Agency GmbH",
            },
        )

    def test_fixed_mapping_rejects_invalid_payload(self):
        with self.assertRaises(ValueError):
            fixed_map_lead({"contact": {"full_name": "Anna", "email": "not-an-email"}})


class DuplicateLeadsTest(unittest.TestCase):
    def test_broken_insert_creates_duplicates(self):
        lead = {"email": "anna@example.de", "message": "Please call me"}
        self.assertEqual(len(broken_insert_leads([lead, dict(lead)])), 2)

    def test_fixed_insert_is_idempotent(self):
        lead = {"email": "anna@example.de", "message": "Please call me"}
        inserted = fixed_insert_leads([lead, dict(lead)])
        self.assertEqual(len(inserted), 1)
        self.assertIn("idempotency_key", inserted[0])


class WrongCompanyMatchTest(unittest.TestCase):
    companies = [
        {"name": "Nordwind Logistics", "domain": "nordwind-logistics.example"},
        {"name": "Nordwind Consulting", "domain": "nordwind-consulting.example"},
    ]

    def test_broken_match_picks_first_similar_company(self):
        match = broken_match_company("max@nordwind-consulting.example", self.companies)
        self.assertEqual(match["name"], "Nordwind Logistics")

    def test_fixed_match_uses_exact_domain(self):
        result = fixed_match_company("max@nordwind-consulting.example", self.companies)
        self.assertEqual(result["status"], "matched")
        self.assertEqual(result["company"]["name"], "Nordwind Consulting")

    def test_fixed_match_sends_unknown_domain_to_review(self):
        result = fixed_match_company("max@unknown.example", self.companies)
        self.assertEqual(result["status"], "review")
        self.assertIsNone(result["company"])


class PaginationRateLimitTest(unittest.TestCase):
    def make_fetcher(self):
        calls = {"page-2": 0}

        def fetch(cursor):
            if cursor is None:
                return {"status": 200, "items": [{"id": 1}, {"id": 2}], "next_cursor": "page-2"}
            if cursor == "page-2":
                calls["page-2"] += 1
                if calls["page-2"] == 1:
                    return {"status": 429, "items": [], "next_cursor": "page-2"}
                return {"status": 200, "items": [{"id": 3}], "next_cursor": "page-3"}
            if cursor == "page-3":
                return {"status": 200, "items": [{"id": 4}], "next_cursor": None}
            raise AssertionError(cursor)

        return fetch

    def test_broken_fetch_loses_pages(self):
        self.assertEqual([item["id"] for item in broken_fetch_all(self.make_fetcher())], [1, 2])

    def test_fixed_fetch_follows_cursor_and_retries_429(self):
        self.assertEqual([item["id"] for item in fixed_fetch_all(self.make_fetcher())], [1, 2, 3, 4])


if __name__ == "__main__":
    unittest.main()
