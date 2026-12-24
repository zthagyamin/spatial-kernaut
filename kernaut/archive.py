"""
Behavioral CKA Fingerprint, Novelty Screening & MAP-Elites Archive.

Implements arXiv:2610.10394v1 Sec. 3.3, Eq. (2), (4), (7), (10), and Appendix A.4.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

import numpy as np


def make_probe_cloud(n_probe: int = 64, dim: int = 16, seed: int = 20261007) -> np.ndarray:
    """Deterministic probe cloud in [0, 1]^dim for behavioral Gram fingerprinting."""
    rng = np.random.default_rng(seed)
    return rng.uniform(0.02, 0.98, size=(n_probe, dim))


def centered_unit_gram(K: np.ndarray) -> np.ndarray:
    """
    Centered unit-Frobenius Gram fingerprint K_bar (Eq. 10):
      K_bar = H K H / ||H K H||_F
    """
    m = K.shape[0]
    H = np.eye(m, dtype=np.float64) - np.ones((m, m), dtype=np.float64) / float(m)
    Kc = H @ (0.5 * (K + K.T)) @ H
    norm = float(np.linalg.norm(Kc, ord="fro"))
    if norm <= 1e-12:
        return np.zeros_like(Kc)
    return Kc / norm


def linear_cka_from_fingerprints(K_bar_1: np.ndarray, K_bar_2: np.ndarray) -> float:
    """Linear CKA similarity in [0, 1] between two centered unit-norm Gram matrices."""
    return float(np.clip(np.sum(K_bar_1 * K_bar_2), 0.0, 1.0))


def novelty_distance(K_bar: np.ndarray, ref_fingerprints: List[np.ndarray]) -> float:
    """Nearest-neighbor Frobenius distance d_nov(k, R) = min_{r in R} ||K_bar - K_bar_r||_F (Eq. 2)."""
    if not ref_fingerprints:
        return 1.0
    return float(min(np.linalg.norm(K_bar - ref, ord="fro") for ref in ref_fingerprints))


def classify_novelty_band(d_nov: float) -> str:
    """Novelty band discretization (Appendix A.4)."""
    if d_nov < 0.03:
        return "duplicate"
    if d_nov < 0.08:
        return "near_ref"
    if d_nov < 0.15:
        return "distinct"
    return "strongly_distinct"


def soft_novelty_penalty(d_nov: float) -> float:
    """Two-hinge soft novelty penalty Omega_nov (Eq. 7)."""
    dup_hinge = 0.025 * max(0.0, 0.03 - d_nov) / 0.03
    near_hinge = 0.008 * max(0.0, 0.08 - d_nov) / 0.08
    return float(dup_hinge + near_hinge)


def stability_conditioning_penalty(K_probe: np.ndarray) -> float:
    """Conditioning penalty Omega_stab = 0.01 * max(0, log10(cond(K + 1e-6 I)) - 4)."""
    m = K_probe.shape[0]
    reg = 0.5 * (K_probe + K_probe.T) + 1e-6 * np.eye(m)
    eigs = np.linalg.eigvalsh(reg)
    lam_min = max(1e-12, float(eigs[0]))
    lam_max = max(1e-12, float(eigs[-1]))
    cond = lam_max / lam_min
    return float(0.01 * max(0.0, math.log10(cond) - 4.0))


@dataclass
class ArchiveEntry:
    name: str
    niche: str
    growth: str
    band: str
    d_nov: float
    train_objective: float
    train_crps: float
    val_crps: Optional[float]
    tuned_params: Dict[str, float]
    fingerprint: np.ndarray = field(repr=False)


class BehavioralArchive:
    """
    Quality-Diversity MAP-Elites archive indexed by c(k) = (niche, growth, band).
    """

    def __init__(self, baseline_fingerprints: Optional[List[np.ndarray]] = None) -> None:
        self.cells: Dict[Tuple[str, str, str], ArchiveEntry] = {}
        self.reference_fingerprints: List[np.ndarray] = list(baseline_fingerprints or [])

    def compute_novelty(self, K_bar: np.ndarray) -> Tuple[float, str]:
        all_refs = self.reference_fingerprints + [e.fingerprint for e in self.cells.values()]
        d = novelty_distance(K_bar, all_refs)
        return d, classify_novelty_band(d)

    def try_insert(self, entry: ArchiveEntry) -> bool:
        key = (entry.niche, entry.growth, entry.band)
        incumbent = self.cells.get(key)
        if incumbent is None or entry.train_objective < incumbent.train_objective:
            self.cells[key] = entry
            return True
        return False

    def elites(self) -> List[ArchiveEntry]:
        return sorted(self.cells.values(), key=lambda e: e.train_objective)
