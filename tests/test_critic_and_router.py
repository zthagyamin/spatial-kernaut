"""
Integration tests for 6-D All-4-Routes Intent Routing and 24-D Zero-LLM Coupled Spatial/Craft Critic.
"""

from __future__ import annotations

import unittest
from pathlib import Path

from critic.diagnose_page import DEFAULT_FROZEN_PATH, diagnose_pages, load_frozen_critic
from critic.intent_router import infer_task_context
from vibe_coding_eval.build_vibe_cases import CASES_DIR, VIBE_CASES_META


class TestCriticAndRouter(unittest.TestCase):
    def test_five_one_sentence_prompts_across_all_four_routes(self) -> None:
        seen_routes = set()
        for meta in VIBE_CASES_META:
            res = infer_task_context(meta["prompt"])
            self.assertEqual(res["matched_archetype"], meta["expected_archetype"])
            self.assertEqual(res["route"], meta["expected_route"])
            self.assertEqual(len(res["context_vector"]), 6)
            seen_routes.add(res["route"])

        self.assertEqual(
            seen_routes,
            {"functional-reading", "brand-editorial", "video-motion", "realtime-spatial"},
        )

    def test_frozen_v2_critic_zero_leakage_and_three_tier_separation(self) -> None:
        self.assertTrue(DEFAULT_FROZEN_PATH.exists(), "frozen_spatial_kernel.json must exist")
        critic = load_frozen_critic(DEFAULT_FROZEN_PATH)
        self.assertEqual(critic["X_sup"].shape[1], 24)

        # Zero data leakage: support set must strictly exclude all 4 sealed test archetypes
        support_archetypes = {s["archetype"] for s in critic["support_records"]}
        self.assertTrue(
            support_archetypes.isdisjoint({"SCN-01", "SCN-08", "SCN-09", "SCN-10"}),
            f"Leaked sealed archetypes into support set: {support_archetypes}",
        )

        # Verify v0_naive < v1_plain < v2_revised on unseen SCN-08 (Case 1)
        c1_prompt = VIBE_CASES_META[0]["prompt"]
        v0_path = CASES_DIR / "case1_coffee_craft" / "v0_naive.html"
        v1_plain_path = Path(__file__).resolve().parent.parent / "archive_v1" / "vibe_coding_eval" / "cases" / "case1_coffee_craft" / "v1_revised.html"
        v2_path = CASES_DIR / "case1_coffee_craft" / "v2_revised.html"

        rep_v0 = diagnose_pages(c1_prompt, v0_path)
        rep_v1 = diagnose_pages(c1_prompt, v1_plain_path)
        rep_v2 = diagnose_pages(c1_prompt, v2_path)

        self.assertFalse(rep_v0["hard_usability_checks"]["all_passed"])
        self.assertTrue(rep_v1["hard_usability_checks"]["all_passed"])
        self.assertTrue(rep_v2["hard_usability_checks"]["all_passed"])

        s0 = rep_v0["gp_spatial_adequacy"]["effective_adequacy_score"]
        s1 = rep_v1["gp_spatial_adequacy"]["effective_adequacy_score"]
        s2 = rep_v2["gp_spatial_adequacy"]["effective_adequacy_score"]
        self.assertLess(s0 + 0.30, s1)
        self.assertLess(s1 + 0.12, s2)
        self.assertEqual(rep_v1["verdict"], "NEEDS_CRAFT_OR_STAGE_UPGRADE")
        self.assertEqual(rep_v2["verdict"], "PASS_HIGH_SPATIAL_AND_SURFACE_CRAFT")

        # Verify unseen SCN-10 (Case 5 Three.js WebGL2 3D space) passes full 24-D critic
        c5_prompt = VIBE_CASES_META[4]["prompt"]
        c5_v2 = CASES_DIR / "case5_synth_space" / "v2_revised.html"
        rep_3d = diagnose_pages(c5_prompt, c5_v2)
        self.assertTrue(rep_3d["hard_usability_checks"]["all_passed"])
        self.assertEqual(rep_3d["verdict"], "PASS_HIGH_SPATIAL_AND_SURFACE_CRAFT")
        self.assertGreater(rep_3d["craft_features"]["spatial_3d_coherence"], 0.80)


if __name__ == "__main__":
    unittest.main()
