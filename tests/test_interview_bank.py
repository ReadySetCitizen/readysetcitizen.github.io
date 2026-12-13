"""Validate the interview data contract without browser or network access."""
import json
import unittest
from pathlib import Path


class InterviewBankTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bank = json.loads((Path(__file__).resolve().parents[1] / "interview" / "bank.json").read_text(encoding="utf-8"))

    def test_unique_prompts_and_sources(self):
        prompts = self.bank["prompts"]
        self.assertTrue(prompts)
        self.assertEqual(len({p["id"] for p in prompts}), len(prompts))
        for p in prompts:
            for key in ("category", "mode", "prompt", "rephrase", "coach"):
                self.assertTrue(p[key].strip(), (p["id"], key))
            self.assertTrue(p["source_topics"])
            self.assertTrue(set(p["source_topics"]) <= self.bank["sources"].keys())

    def test_profile_fields_and_conditions(self):
        profiles = self.bank["profiles"]
        self.assertTrue(profiles)
        self.assertEqual(len({p["id"] for p in profiles}), len(profiles))
        for prompt in self.bank["prompts"]:
            for profile in profiles:
                condition = prompt.get("condition")
                if condition:
                    self.assertIn(condition["field"], profile)
                    if profile[condition["field"]] != condition["equals"]:
                        continue
                if "profile_field" in prompt:
                    self.assertIn(prompt["profile_field"], profile, prompt["id"])

    def test_review_metadata_and_simulation_boundaries(self):
        self.assertEqual(self.bank["form_edition"], "01/20/25")
        self.assertIn("draft", self.bank["status"])
        for prompt in self.bank["prompts"]:
            self.assertIn(prompt["mode"], {"profile", "conversation", "simulation"})
            if prompt["mode"] == "simulation":
                self.assertNotIn("profile_field", prompt)
                self.assertNotIn("expected_answer", prompt)
                self.assertNotIn("eligibility_result", prompt)
            if prompt["mode"] == "profile":
                self.assertIn("profile_field", prompt)

    def test_conditional_paths(self):
        profiles = {p["id"]: p for p in self.bank["profiles"]}
        def applicable(profile):
            return {p["id"] for p in self.bank["prompts"] if not p.get("condition") or profile[p["condition"]["field"]] == p["condition"]["equals"]}
        a,b,c = (applicable(profiles[key]) for key in ("sample-a","sample-b","sample-c"))
        self.assertIn("travel-02", a)
        self.assertNotIn("travel-02", b)
        self.assertIn("family-05", b)
        self.assertNotIn("family-05", c)
        self.assertNotIn("identity-08", a)
        self.assertIn("identity-08", c)
        self.assertIn("travel-08", c)
        self.assertNotIn("travel-08", a)
        self.assertIn("residence-05", c)
        self.assertNotIn("residence-05", b)

    def test_no_duplicate_exam_banks(self):
        self.assertEqual({s["type"] for s in self.bank["test_sections"]}, {"civics", "reading", "writing"})


if __name__ == "__main__":
    unittest.main()
