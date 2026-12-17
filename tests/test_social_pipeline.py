import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from social_pipeline import (  # noqa: E402
    PLATFORMS,
    apply_approval,
    create_publish_jobs,
    score_idea,
    validate_llm_choice,
)


class SocialPipelineTest(unittest.TestCase):
    def test_all_platforms_are_covered(self):
        expected = {
            "instagram", "facebook", "threads", "whatsapp", "messenger", "tiktok",
            "youtube", "linkedin", "x", "pinterest", "reddit", "telegram",
            "discord", "slack", "bluesky", "mastodon", "twitch", "snapchat",
        }
        self.assertEqual(set(PLATFORMS), expected)

    def test_score_idea(self):
        self.assertEqual(score_idea(10, 10, 10, 0), 100)
        self.assertLess(score_idea(2, 2, 2, 9), score_idea(9, 8, 9, 3))

    def test_llm_choice(self):
        self.assertEqual(
            validate_llm_choice("Anthropic", "balanced"),
            {"provider": "anthropic", "profile": "balanced"},
        )
        with self.assertRaises(ValueError):
            validate_llm_choice("ollama", "quality")

    def test_publish_jobs_are_idempotent(self):
        jobs = create_publish_jobs("cmp_1", ["LinkedIn", "instagram", "whatsapp"], 3)
        self.assertEqual(jobs[0]["idempotency_key"], "cmp_1:linkedin:v3")
        self.assertTrue(all(job["status"] == "awaiting_approval" for job in jobs))

    def test_approval_transition(self):
        job = create_publish_jobs("cmp_1", ["slack"], 1)[0]
        self.assertEqual(apply_approval(job, "approve")["status"], "approved")
        self.assertEqual(apply_approval(job, "regenerate")["status"], "generating")


if __name__ == "__main__":
    unittest.main()
