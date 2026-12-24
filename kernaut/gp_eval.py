"""
Exact Gaussian Process Posterior, Marginal Likelihood Outer Fit, CRPS Scoring,
and Deterministic Halton Low-Discrepancy Parameter Tuner.

Implements arXiv:2610.10394v1 Sec. 3.4, Eq. (11)-(13), and Appendix A.4.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Callable, Dict, List, Optional, Sequence, Tuple

import numpy as np
from scipy.linalg import cho_solve, cholesky
from scipy.stats import norm

HALTON_PRIMES: Tuple[int, ...] = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
OUTER_SIGNAL_VARS: Tuple[float, ...] = (0.1, 0.3, 1.0, 3.0)
OUTER_NOISE_VARS: Tuple[float, ...] = (1e-4, 1e-3, 1e-2, 1e-1)


@dataclass
class Episode:
    episode_id: str
    X_ctx: np.ndarray   # (n_ctx, d)
    y_ctx: np.ndarray   # (n_ctx,)
    X_tar: np.ndarray   # (n_tar, d)
    y_tar: np.ndarray   # (n_tar,)
    meta_tar: Optional[List[Dict[str, str]]] = None


def gaussian_crps(mu: np.ndarray, sigma: np.ndarray, y: np.ndarray) -> np.ndarray:
    """
    Closed-form Continuous Ranked Probability Score for Gaussian predictive N(mu, sigma^2)
    (Gneiting & Raftery 2007; arXiv:2610.10394 Eq. 11). Lower is better.
    """
    sig = np.maximum(1e-6, np.asarray(sigma, dtype=np.float64))
    u = (np.asarray(y, dtype=np.float64) - np.asarray(mu, dtype=np.float64)) / sig
    return sig * (u * (2.0 * norm.cdf(u) - 1.0) + 2.0 * norm.pdf(u) - 1.0 / math.sqrt(math.pi))


def fit_predict_exact_gp(
    k_fn: Callable[[np.ndarray, np.ndarray], np.ndarray],
    X_ctx: np.ndarray,
    y_ctx: np.ndarray,
    X_tar: np.ndarray,
) -> Tuple[np.ndarray, np.ndarray, Dict[str, float]]:
    """
    Fit outer signal variance sigma_f^2 and noise variance sigma_n^2 on (X_ctx, y_ctx)
    by Type-II Maximum Marginal Likelihood (Eq. 13), then return predictive mean & std on X_tar.
    """
    y_mean = float(np.mean(y_ctx))
    y_centered = np.asarray(y_ctx, dtype=np.float64) - y_mean
    n = X_ctx.shape[0]

    K_xx_raw = 0.5 * (k_fn(X_ctx, X_ctx) + k_fn(X_ctx, X_ctx).T)
    diag_scale = max(1e-8, float(np.mean(np.diag(K_xx_raw))))
    K_xx = K_xx_raw / diag_scale
    K_xs = k_fn(X_ctx, X_tar) / diag_scale
    K_ss_diag = np.maximum(0.0, np.diag(k_fn(X_tar, X_tar)) / diag_scale)

    best_lml = -float("inf")
    best_pair = (1.0, 1e-2)
    best_L: Optional[np.ndarray] = None
    best_alpha: Optional[np.ndarray] = None

    eye_n = np.eye(n, dtype=np.float64)
    for sf2 in OUTER_SIGNAL_VARS:
        for sn2 in OUTER_NOISE_VARS:
            C = sf2 * K_xx + (sn2 + 1e-8) * eye_n
            try:
                L = cholesky(C, lower=True, check_finite=False)
            except np.linalg.LinAlgError:
                continue
            alpha = cho_solve((L, True), y_centered, check_finite=False)
            log_det = 2.0 * float(np.sum(np.log(np.diag(L))))
            lml = -0.5 * float(y_centered @ alpha) - 0.5 * log_det - 0.5 * n * math.log(2.0 * math.pi)
            if lml > best_lml:
                best_lml = lml
                best_pair = (sf2, sn2)
                best_L = L
                best_alpha = alpha

    if best_L is None or best_alpha is None:
        # Ultra-safe fallback ridge
        sf2, sn2 = 1.0, 0.1
        C = sf2 * K_xx + sn2 * eye_n
        best_L = cholesky(C + 1e-4 * eye_n, lower=True)
        best_alpha = cho_solve((best_L, True), y_centered)
    else:
        sf2, sn2 = best_pair

    mu_tar = y_mean + sf2 * (K_xs.T @ best_alpha)
    v = np.linalg.solve(best_L, sf2 * K_xs)
    var_latent = np.maximum(1e-9, sf2 * K_ss_diag - np.sum(v * v, axis=0))
    std_pred = np.sqrt(var_latent + sn2)

    return mu_tar, std_pred, {"sigma_f2": sf2, "sigma_n2": sn2, "lml": best_lml, "diag_scale": diag_scale}


def evaluate_kernel_on_episodes(
    k_eval: Callable[[np.ndarray, np.ndarray, Optional[Dict[str, float]]], np.ndarray],
    episodes: Sequence[Episode],
    params: Optional[Dict[str, float]] = None,
) -> Dict[str, float]:
    """Evaluate average CRPS, RMSE, and NLL across a collection of GP episodes."""
    crps_vals: List[float] = []
    sq_errs: List[float] = []
    nll_vals: List[float] = []

    bound_k = lambda A, B: k_eval(A, B, params)
    for ep in episodes:
        mu, std, _ = fit_predict_exact_gp(bound_k, ep.X_ctx, ep.y_ctx, ep.X_tar)
        c_vec = gaussian_crps(mu, std, ep.y_tar)
        crps_vals.extend(c_vec.tolist())
        sq_errs.extend(((mu - ep.y_tar) ** 2).tolist())
        nll = 0.5 * np.log(2.0 * math.pi * (std ** 2)) + 0.5 * (((ep.y_tar - mu) / std) ** 2)
        nll_vals.extend(nll.tolist())

    return {
        "crps": float(np.mean(crps_vals)),
        "rmse": float(math.sqrt(float(np.mean(sq_errs)))),
        "nll": float(np.mean(nll_vals)),
    }


def _van_der_corput(index: int, base: int) -> float:
    result = 0.0
    f = 1.0 / float(base)
    i = index
    while i > 0:
        result += f * (i % base)
        i //= base
        f /= float(base)
    return result


def halton_point(index: int, dim: int) -> np.ndarray:
    assert dim <= len(HALTON_PRIMES), f"Max {len(HALTON_PRIMES)} tunable parameters supported"
    return np.asarray([_van_der_corput(index, HALTON_PRIMES[j]) for j in range(dim)], dtype=np.float64)


def tune_parameters_halton(
    k_eval: Callable[[np.ndarray, np.ndarray, Optional[Dict[str, float]]], np.ndarray],
    param_bounds: Dict[str, Tuple[float, float]],
    default_params: Dict[str, float],
    episodes: Sequence[Episode],
    n_trials: int = 24,
) -> Tuple[Dict[str, float], float, float]:
    """
    Deterministic Halton sequence hyperparameter tuning on Meta-Train episodes
    with complexity penalty 1e-3 * log(1 + p) (arXiv:2610.10394 Appendix A.4).
    Returns (best_params, best_raw_crps, complexity_penalized_crps).
    """
    keys = list(param_bounds.keys())
    p_dim = len(keys)
    comp_pen = 1e-3 * math.log(1.0 + p_dim)

    if p_dim == 0:
        metrics = evaluate_kernel_on_episodes(k_eval, episodes, default_params)
        return dict(default_params), metrics["crps"], metrics["crps"]

    candidates: List[Dict[str, float]] = [dict(default_params)]
    for idx in range(1, n_trials):
        u = halton_point(idx, p_dim)
        proposal = dict(default_params)
        for j, k_name in enumerate(keys):
            lo, hi = param_bounds[k_name]
            proposal[k_name] = float(lo + u[j] * (hi - lo))
        candidates.append(proposal)

    best_params = dict(default_params)
    best_crps = float("inf")
    for cand in candidates:
        try:
            m = evaluate_kernel_on_episodes(k_eval, episodes, cand)
        except Exception:
            continue
        if np.isfinite(m["crps"]) and m["crps"] < best_crps:
            best_crps = m["crps"]
            best_params = cand

    return best_params, best_crps, best_crps + comp_pen
