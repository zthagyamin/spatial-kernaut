"""
KERNAUT Autoresearch Campaign Runner (Meta-Train -> Meta-Val Selection -> Sealed Meta-Test).

Follows Algorithm 1-3 of arXiv:2610.10394v1:
  1. Certify and tune baseline kernels on Meta-Train to populate reference fingerprints.
  2. Screen every candidate in the pool through Static AST + Tier 0-2 Verification Ladder.
  3. Tune certified candidates via deterministic Halton search on Meta-Train ONLY.
  4. Compute probe behavioral fingerprint K_bar, novelty distance d_nov, and MAP-Elites cell insertion.
  5. Select the single frozen champion kernel k* strictly by Meta-Validation CRPS
     (never opening Sealed Meta-Test during search, tuning, or selection).
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any, Dict, List, Sequence

import numpy as np

from kernaut.archive import (
    ArchiveEntry,
    BehavioralArchive,
    centered_unit_gram,
    make_probe_cloud,
    soft_novelty_penalty,
    stability_conditioning_penalty,
)
from kernaut.contracts import KernelSpec, build_kernel_evaluator, verify_candidate
from kernaut.gp_eval import Episode, evaluate_kernel_on_episodes, tune_parameters_halton


@dataclass
class CampaignResult:
    champion_spec: KernelSpec
    champion_params: Dict[str, float]
    champion_val_crps: float
    baseline_records: List[Dict[str, Any]]
    candidate_records: List[Dict[str, Any]]
    archive_summary: List[Dict[str, Any]]
    elapsed_sec: float


def run_kernaut_campaign(
    baseline_specs: Sequence[KernelSpec],
    candidate_specs: Sequence[KernelSpec],
    train_episodes: Sequence[Episode],
    val_episodes: Sequence[Episode],
    halton_trials: int = 28,
) -> CampaignResult:
    t0 = time.perf_counter()
    X_probe = make_probe_cloud(n_probe=64, dim=24, seed=20261007)

    baseline_fingerprints: List[np.ndarray] = []
    baseline_records: List[Dict[str, Any]] = []

    for b_spec in baseline_specs:
        rep = verify_candidate(b_spec)
        if not rep.passed:
            raise RuntimeError(f"Baseline {b_spec.name} failed verification: {rep.reason}")
        k_eval = build_kernel_evaluator(b_spec)
        tuned_p, train_crps, _ = tune_parameters_halton(
            k_eval, b_spec.param_bounds, b_spec.default_params, train_episodes, n_trials=halton_trials
        )
        val_metrics = evaluate_kernel_on_episodes(k_eval, val_episodes, tuned_p)
        K_probe = k_eval(X_probe, X_probe, tuned_p)
        fp = centered_unit_gram(K_probe)
        baseline_fingerprints.append(fp)
        baseline_records.append(
            {
                "name": b_spec.name,
                "niche": b_spec.niche,
                "contract": b_spec.contract,
                "tuned_params": tuned_p,
                "train_crps": round(train_crps, 6),
                "val_crps": round(val_metrics["crps"], 6),
                "val_rmse": round(val_metrics["rmse"], 6),
            }
        )

    archive = BehavioralArchive(baseline_fingerprints=baseline_fingerprints)
    candidate_records: List[Dict[str, Any]] = []

    spec_by_name: Dict[str, KernelSpec] = {s.name: s for s in candidate_specs}

    for c_spec in candidate_specs:
        rep_init = verify_candidate(c_spec)
        if not rep_init.passed:
            candidate_records.append(
                {
                    "name": c_spec.name,
                    "niche": c_spec.niche,
                    "contract": c_spec.contract,
                    "verified": False,
                    "failed_stage": rep_init.failed_stage,
                    "reason": rep_init.reason,
                }
            )
            continue

        k_eval = build_kernel_evaluator(c_spec)
        tuned_p, train_crps, comp_crps = tune_parameters_halton(
            k_eval, c_spec.param_bounds, c_spec.default_params, train_episodes, n_trials=halton_trials
        )
        # Re-verify Tier 0-2 at the tuned hyperparameters
        rep_tuned = verify_candidate(c_spec, params=tuned_p)
        if not rep_tuned.passed:
            candidate_records.append(
                {
                    "name": c_spec.name,
                    "niche": c_spec.niche,
                    "contract": c_spec.contract,
                    "verified": False,
                    "failed_stage": rep_tuned.failed_stage,
                    "reason": rep_tuned.reason,
                }
            )
            continue

        K_probe = k_eval(X_probe, X_probe, tuned_p)
        fp = centered_unit_gram(K_probe)
        d_nov, band = archive.compute_novelty(fp)
        omega_nov = soft_novelty_penalty(d_nov)
        omega_stab = stability_conditioning_penalty(K_probe)
        train_obj = comp_crps + omega_nov + omega_stab

        val_metrics = evaluate_kernel_on_episodes(k_eval, val_episodes, tuned_p)
        entry = ArchiveEntry(
            name=c_spec.name,
            niche=c_spec.niche,
            growth=c_spec.growth,
            band=band,
            d_nov=d_nov,
            train_objective=train_obj,
            train_crps=train_crps,
            val_crps=val_metrics["crps"],
            tuned_params=tuned_p,
            fingerprint=fp,
        )
        inserted = archive.try_insert(entry)

        candidate_records.append(
            {
                "name": c_spec.name,
                "niche": c_spec.niche,
                "growth": c_spec.growth,
                "contract": c_spec.contract,
                "verified": True,
                "highest_tier": rep_tuned.highest_tier,
                "min_eigenvalue": rep_tuned.min_eigenvalue,
                "max_metamorphic_err": max(rep_tuned.metamorphic_errors.values()),
                "d_nov": round(d_nov, 4),
                "novelty_band": band,
                "inserted_in_archive": inserted,
                "train_crps": round(train_crps, 6),
                "train_objective": round(train_obj, 6),
                "val_crps": round(val_metrics["crps"], 6),
                "val_rmse": round(val_metrics["rmse"], 6),
                "tuned_params": tuned_p,
            }
        )

    # Select frozen champion strictly from verified non-duplicate archive elites by Meta-Val CRPS
    eligible = [
        r for r in candidate_records if r.get("verified") and r.get("novelty_band") != "duplicate"
    ]
    if not eligible:
        eligible = [r for r in candidate_records if r.get("verified")]
    best_rec = min(eligible, key=lambda r: (r["val_crps"], r["train_objective"]))

    archive_summary = [
        {
            "cell": f"{e.niche} | {e.growth} | {e.band}",
            "name": e.name,
            "d_nov": round(e.d_nov, 4),
            "train_crps": round(e.train_crps, 6),
            "train_objective": round(e.train_objective, 6),
            "val_crps": round(e.val_crps or 0.0, 6),
        }
        for e in archive.elites()
    ]

    return CampaignResult(
        champion_spec=spec_by_name[best_rec["name"]],
        champion_params=best_rec["tuned_params"],
        champion_val_crps=best_rec["val_crps"],
        baseline_records=baseline_records,
        candidate_records=candidate_records,
        archive_summary=archive_summary,
        elapsed_sec=time.perf_counter() - t0,
    )
