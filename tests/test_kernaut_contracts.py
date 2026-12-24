"""
Unit & Canary Verification Suite for Certified Kernel Autoresearch v2 (24-D `kernaut`).

Verifies:
1. All 6 baseline kernels (including `baseline_v1_spatial_only` ablation) pass Static AST + Tier 0 + Tier 1 + Tier 2.
2. All 11 candidate kernels across all 7 KERNAUT niches pass Static AST + Tier 0-2 in 24-D.
3. All 5 Appendix A.6 diagnostic canaries fail at their exact expected gate:
   - Canary 1 (batch_mean_normalizer) -> caught at Tier 2 (subset/extension)
   - Canary 2 (hidden_rng_noise)      -> caught at Static AST gate
   - Canary 3 (dimension_hardcoded)   -> caught at Tier 0 (multi-dim execution)
   - Canary 4 (duplicate_index_nugget)-> caught at Tier 2 (duplicate consistency)
   - Canary 5 (scale_indefinite_tanh) -> caught at Tier 1 (multi-scale PSD)
4. Behavioral CKA fingerprint invariance & Halton deterministic reproducibility in 24-D.
"""

from __future__ import annotations

import unittest

import numpy as np

from extractor.schema import TOTAL_DIM
from kernaut.archive import centered_unit_gram, linear_cka_from_fingerprints, make_probe_cloud
from kernaut.candidates import get_baseline_specs, get_candidate_pool, get_diagnostic_canaries
from kernaut.contracts import build_kernel_evaluator, verify_candidate
from kernaut.gp_eval import halton_point


class TestKernautContracts(unittest.TestCase):
    def test_schema_is_24d_and_all_baselines_pass_tier2(self) -> None:
        self.assertEqual(TOTAL_DIM, 24)
        baselines = get_baseline_specs()
        self.assertGreaterEqual(len(baselines), 6)
        names = {b.name for b in baselines}
        self.assertIn("baseline_v1_spatial_only", names)

        for spec in baselines:
            rep = verify_candidate(spec)
            self.assertTrue(
                rep.passed, f"Baseline {spec.name} failed at {rep.failed_stage}: {rep.reason}"
            )
            self.assertEqual(rep.highest_tier, 2)

    def test_all_candidates_pass_tier2_across_all_7_niches(self) -> None:
        pool = get_candidate_pool()
        self.assertGreaterEqual(len(pool), 11)
        niches = {s.niche for s in pool}
        expected_niches = {
            "input_geometry",
            "feature_projection",
            "additive_interaction",
            "spectral_periodic",
            "multires_local",
            "residual_composite",
            "open_ended",
        }
        self.assertEqual(niches, expected_niches)

        for spec in pool:
            rep = verify_candidate(spec)
            self.assertTrue(
                rep.passed, f"Candidate {spec.name} failed at {rep.failed_stage}: {rep.reason}"
            )
            self.assertEqual(rep.highest_tier, 2)
            self.assertGreaterEqual(rep.min_eigenvalue, -1e-8)

    def test_all_five_diagnostic_canaries_rejected(self) -> None:
        canaries = {c.name: c for c in get_diagnostic_canaries()}

        r1 = verify_candidate(canaries["canary_1_batch_mean_normalizer"])
        self.assertFalse(r1.passed)
        self.assertIn(r1.failed_stage, ("tier2_subset", "tier2_extension"))

        r2 = verify_candidate(canaries["canary_2_hidden_rng_noise"])
        self.assertFalse(r2.passed)
        self.assertEqual(r2.failed_stage, "static_ast")

        r3 = verify_candidate(canaries["canary_3_dimension_hardcoded"])
        self.assertFalse(r3.passed)
        self.assertEqual(r3.failed_stage, "tier0_exec")

        r4 = verify_candidate(canaries["canary_4_duplicate_index_nugget"])
        self.assertFalse(r4.passed)
        self.assertEqual(r4.failed_stage, "tier2_duplicate")

        r5 = verify_candidate(canaries["canary_5_scale_indefinite_tanh"])
        self.assertFalse(r5.passed)
        self.assertEqual(r5.failed_stage, "tier1_psd")

    def test_cka_scale_invariance_and_halton_determinism_24d(self) -> None:
        X_probe = make_probe_cloud(n_probe=32, dim=24)
        rbf_spec = next(b for b in get_baseline_specs() if b.name == "baseline_rbf")
        k_eval = build_kernel_evaluator(rbf_spec)
        K1 = k_eval(X_probe, X_probe, {"ell": 1.2})
        K2 = 7.5 * K1  # Positive global amplitude scaling
        fp1 = centered_unit_gram(K1)
        fp2 = centered_unit_gram(K2)
        self.assertAlmostEqual(linear_cka_from_fingerprints(fp1, fp2), 1.0, places=9)

        h_a = halton_point(17, 8)
        h_b = halton_point(17, 8)
        np.testing.assert_allclose(h_a, h_b, rtol=0, atol=0)


if __name__ == "__main__":
    unittest.main()
