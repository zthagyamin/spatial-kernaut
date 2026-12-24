"""
PSD-Preserving Construction Contracts & Tier 0-2 Verification Ladder.

Implements the exact mathematical and static/dynamic verification framework of:
  Suwandi, Yin, & Murphy (2026), "Kernel Autoresearch for Open-Ended Model Discovery",
  arXiv:2610.10394v1, Sections 3.1-3.2, Appendix A.4-A.6, Appendix H.2.
"""

from __future__ import annotations

import ast
import math
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Tuple

import numpy as np

ALLOWED_CONTRACTS = {
    "feature_map",
    "residual_feature_map",
    "input_transform",
    "residual_input_transform",
    "spectral",
    "closure",
}

FORBIDDEN_AST_NAMES = {
    "random",
    "rng",
    "default_rng",
    "randn",
    "rand",
    "randint",
    "choice",
    "open",
    "eval",
    "exec",
    "__import__",
    "globals",
    "locals",
    "setattr",
    "delattr",
    " subprocess",
    "os",
    "sys",
}


def _sqdist(X: np.ndarray, Z: np.ndarray) -> np.ndarray:
    x2 = np.sum(X * X, axis=1, keepdims=True)
    z2 = np.sum(Z * Z, axis=1, keepdims=True).T
    return np.maximum(0.0, x2 + z2 - 2.0 * (X @ Z.T))


def trusted_base_kernel(
    kind: str,
    X: np.ndarray,
    Z: np.ndarray,
    lengthscale: float = 1.0,
    alpha: float = 1.0,
    scale: float = 1.0,
) -> np.ndarray:
    """Trusted library PSD kernels K_0 (arXiv:2610.10394 Sec. 3.1 & Appendix H.2)."""
    ell = max(1e-4, float(lengthscale))
    X_s = X / ell
    Z_s = Z / ell

    if kind == "linear":
        return (float(scale) ** 2) * (X_s @ Z_s.T)

    r2 = _sqdist(X_s, Z_s)
    if kind == "rbf":
        return np.exp(-0.5 * r2)
    if kind == "matern32":
        r = np.sqrt(r2 + 1e-16)
        s3 = math.sqrt(3.0) * r
        return (1.0 + s3) * np.exp(-s3)
    if kind == "matern52":
        r = np.sqrt(r2 + 1e-16)
        s5 = math.sqrt(5.0) * r
        return (1.0 + s5 + (5.0 / 3.0) * r2) * np.exp(-s5)
    if kind == "rq":
        a = max(0.05, float(alpha))
        return np.power(1.0 + r2 / (2.0 * a), -a)
    raise ValueError(f"Unknown trusted base kernel: {kind}")


@dataclass
class KernelSpec:
    name: str
    niche: str
    growth: str  # "bounded" or "growing"
    contract: str
    param_bounds: Dict[str, Tuple[float, float]] = field(default_factory=dict)
    default_params: Dict[str, float] = field(default_factory=dict)
    source_code: str = ""
    base_kernel: str = "matern52"
    closure_tree: Optional[Dict[str, Any]] = None
    description: str = ""
    # Only used in unit tests to inject raw broken functions for canary verification
    raw_fn: Optional[Callable[[np.ndarray, np.ndarray, Dict[str, float]], np.ndarray]] = None


@dataclass
class VerificationReport:
    passed: bool
    highest_tier: int  # -1 failed AST, 0 passed T0, 1 passed T1, 2 passed T2
    failed_stage: Optional[str] = None
    reason: Optional[str] = None
    max_sym_error: float = 0.0
    min_eigenvalue: float = 0.0
    metamorphic_errors: Dict[str, float] = field(default_factory=dict)


def verify_ast_purity(source_code: str, contract: str) -> Tuple[bool, Optional[str]]:
    """
    Static AST gate enforcing pure, stateless point-level / spectral kernel definitions:
    no external imports (except math/numpy), no RNG, no globals/nonlocals, no mutable defaults.
    """
    if contract == "closure":
        return True, None
    if contract not in ALLOWED_CONTRACTS:
        return False, f"Unsupported or uncertified contract '{contract}'"
    if not source_code.strip():
        return False, "Empty source_code for programmatic contract"

    try:
        tree = ast.parse(source_code)
    except SyntaxError as exc:
        return False, f"SyntaxError: {exc}"

    required_fn = {
        "feature_map": "feature_point",
        "residual_feature_map": "feature_point",
        "input_transform": "transform_point",
        "residual_input_transform": "transform_point",
        "spectral": "spectral_components",
    }[contract]

    found_required = False
    for node in ast.walk(tree):
        if isinstance(node, (ast.Global, ast.Nonlocal)):
            return False, "Global/Nonlocal state mutation is forbidden"
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name not in ("math", "numpy"):
                    return False, f"Forbidden import '{alias.name}'"
        if isinstance(node, ast.ImportFrom):
            if node.module not in ("math", "numpy"):
                return False, f"Forbidden import from '{node.module}'"
        if isinstance(node, ast.Name) and node.id in FORBIDDEN_AST_NAMES:
            return False, f"Forbidden identifier '{node.id}'"
        if isinstance(node, ast.Attribute) and node.attr in FORBIDDEN_AST_NAMES:
            return False, f"Forbidden attribute '{node.attr}'"
        if isinstance(node, ast.FunctionDef):
            if node.name == required_fn:
                found_required = True
            for d in node.args.defaults + node.args.kw_defaults:
                if d is not None and isinstance(d, (ast.List, ast.Dict, ast.Set, ast.Call)):
                    return False, f"Mutable default argument in '{node.name}'"

    if not found_required:
        return False, f"Contract '{contract}' requires function '{required_fn}'"
    return True, None


def _compile_point_callable(source_code: str, fn_name: str) -> Callable[..., Any]:
    safe_globals: Dict[str, Any] = {
        "__builtins__": {
            "abs": abs,
            "min": min,
            "max": max,
            "len": len,
            "range": range,
            "enumerate": enumerate,
            "zip": zip,
            "float": float,
            "int": int,
            "bool": bool,
            "sum": sum,
            "tuple": tuple,
            "list": list,
        },
        "np": np,
        "math": math,
    }
    local_ns: Dict[str, Any] = {}
    exec(compile(source_code, "<kernaut_candidate>", "exec"), safe_globals, local_ns)
    return local_ns[fn_name]


def _slice_dims_polymorphic(X: np.ndarray, dim_group: Optional[str]) -> np.ndarray:
    """
    Map semantic slice names ('spatial', 'craft', 'perceptual', 'context', 'all')
    polymorphically across both d=24 domain inputs [g(12), p(6), c(6)] and smaller
    trial dimensions d in Tier 0/1/2 checks.
    """
    if dim_group is None or dim_group == "all":
        return X
    d = X.shape[1]
    c_dim = 6 if d == 24 else max(1, d // 4)
    p_dim = 6 if d == 24 else max(1, d // 4)
    s_dim = max(1, d - c_dim - p_dim)
    if dim_group == "spatial":
        return X[:, :s_dim]
    if dim_group == "craft":
        return X[:, s_dim : s_dim + p_dim]
    if dim_group == "perceptual":
        return X[:, : d - c_dim]
    if dim_group == "context":
        return X[:, d - c_dim :]
    raise ValueError(f"Unknown dim_group: {dim_group}")


def _eval_closure_tree(
    node: Dict[str, Any], X: np.ndarray, Z: np.ndarray, params: Dict[str, float]
) -> np.ndarray:
    op = node["op"]
    if op == "leaf":
        sub_X = _slice_dims_polymorphic(X, node.get("dims"))
        sub_Z = _slice_dims_polymorphic(Z, node.get("dims"))
        ell_val = params.get(node.get("ell_param", ""), node.get("ell", 1.0))
        alpha_val = params.get(node.get("alpha_param", ""), node.get("alpha", 1.0))
        scale_val = params.get(node.get("scale_param", ""), node.get("scale", 1.0))
        return trusted_base_kernel(
            node["kernel"], sub_X, sub_Z, lengthscale=ell_val, alpha=alpha_val, scale=scale_val
        )
    if op == "scale":
        raw_w = params.get(node.get("weight_param", ""), node.get("weight", 1.0))
        w_nonneg = float(raw_w) ** 2
        return w_nonneg * _eval_closure_tree(node["child"], X, Z, params)
    if op == "sum":
        mats = [_eval_closure_tree(ch, X, Z, params) for ch in node["children"]]
        out = mats[0].copy()
        for m in mats[1:]:
            out = out + m
        return out
    if op == "prod":
        mats = [_eval_closure_tree(ch, X, Z, params) for ch in node["children"]]
        out = mats[0].copy()
        for m in mats[1:]:
            out = out * m  # Schur product preserves PSD (Schur product theorem)
        return out
    raise ValueError(f"Unknown closure op '{op}'")


def build_kernel_evaluator(
    spec: KernelSpec,
) -> Callable[[np.ndarray, np.ndarray, Optional[Dict[str, float]]], np.ndarray]:
    """
    Assemble a PSD-by-construction kernel evaluator K(X, Z, params) from a KernelSpec.
    Point-level functions are invoked strictly on single 1-D points x in R^d so they
    can never inspect batch statistics, row order, or peer test points.
    """
    if spec.contract == "raw_diagnostic" and spec.raw_fn is not None:
        def _raw_eval(X: np.ndarray, Z: np.ndarray, params: Optional[Dict[str, float]] = None) -> np.ndarray:
            p = dict(spec.default_params)
            if params:
                p.update(params)
            return spec.raw_fn(np.asarray(X, dtype=np.float64), np.asarray(Z, dtype=np.float64), p)
        return _raw_eval

    if spec.contract == "closure":
        assert spec.closure_tree is not None, "closure contract requires closure_tree"
        def _closure_eval(X: np.ndarray, Z: np.ndarray, params: Optional[Dict[str, float]] = None) -> np.ndarray:
            p = dict(spec.default_params)
            if params:
                p.update(params)
            return _eval_closure_tree(
                spec.closure_tree,
                np.asarray(X, dtype=np.float64),
                np.asarray(Z, dtype=np.float64),
                p,
            )
        return _closure_eval

    if spec.contract in ("feature_map", "residual_feature_map"):
        fn = _compile_point_callable(spec.source_code, "feature_point")

        def _fmap_eval(X: np.ndarray, Z: np.ndarray, params: Optional[Dict[str, float]] = None) -> np.ndarray:
            p = dict(spec.default_params)
            if params:
                p.update(params)
            X_arr = np.asarray(X, dtype=np.float64)
            Z_arr = np.asarray(Z, dtype=np.float64)
            phi_X = np.vstack([np.asarray(fn(X_arr[i].copy(), p), dtype=np.float64).ravel() for i in range(X_arr.shape[0])])
            phi_Z = np.vstack([np.asarray(fn(Z_arr[j].copy(), p), dtype=np.float64).ravel() for j in range(Z_arr.shape[0])])
            gram = phi_X @ phi_Z.T
            if spec.contract == "feature_map":
                return gram
            base_ell = p.get("base_ell", 1.2)
            w_res = p.get("w_res", 0.6)
            K0 = trusted_base_kernel(spec.base_kernel, X_arr, Z_arr, lengthscale=base_ell)
            return K0 + (float(w_res) ** 2) * gram

        return _fmap_eval

    if spec.contract in ("input_transform", "residual_input_transform"):
        fn = _compile_point_callable(spec.source_code, "transform_point")

        def _pullback_eval(X: np.ndarray, Z: np.ndarray, params: Optional[Dict[str, float]] = None) -> np.ndarray:
            p = dict(spec.default_params)
            if params:
                p.update(params)
            X_arr = np.asarray(X, dtype=np.float64)
            Z_arr = np.asarray(Z, dtype=np.float64)
            U_X = np.vstack([np.asarray(fn(X_arr[i].copy(), p), dtype=np.float64).ravel() for i in range(X_arr.shape[0])])
            U_Z = np.vstack([np.asarray(fn(Z_arr[j].copy(), p), dtype=np.float64).ravel() for j in range(Z_arr.shape[0])])
            pull_ell = p.get("pull_ell", 1.0)
            alpha = p.get("rq_alpha", 1.0)
            K_pull = trusted_base_kernel(spec.base_kernel, U_X, U_Z, lengthscale=pull_ell, alpha=alpha)
            if spec.contract == "input_transform":
                return K_pull
            base_ell = p.get("base_ell", 1.4)
            w_res = p.get("w_res", 0.7)
            K0 = trusted_base_kernel("matern52", X_arr, Z_arr, lengthscale=base_ell)
            return K0 + (float(w_res) ** 2) * K_pull

        return _pullback_eval

    if spec.contract == "spectral":
        fn = _compile_point_callable(spec.source_code, "spectral_components")

        def _spectral_eval(X: np.ndarray, Z: np.ndarray, params: Optional[Dict[str, float]] = None) -> np.ndarray:
            p = dict(spec.default_params)
            if params:
                p.update(params)
            X_arr = np.asarray(X, dtype=np.float64)
            Z_arr = np.asarray(Z, dtype=np.float64)
            freqs, raw_w = fn(int(X_arr.shape[1]), p)
            freqs_arr = np.asarray(freqs, dtype=np.float64)
            raw_w_arr = np.asarray(raw_w, dtype=np.float64).ravel()
            if freqs_arr.ndim != 2 or freqs_arr.shape[1] != X_arr.shape[1]:
                raise ValueError("spectral_components returned invalid frequency shape")
            M = max(1, freqs_arr.shape[0])
            weights = (raw_w_arr ** 2) / float(M)  # Nonnegative Bochner weights w_j >= 0
            # cos(w^T (x - z)) = cos(w^T x) cos(w^T z) + sin(w^T x) sin(w^T z)
            proj_X = X_arr @ freqs_arr.T  # (n, M)
            proj_Z = Z_arr @ freqs_arr.T  # (m, M)
            rt_w = np.sqrt(weights)[None, :]
            phi_X = np.hstack([rt_w * np.cos(proj_X), rt_w * np.sin(proj_X)])
            phi_Z = np.hstack([rt_w * np.cos(proj_Z), rt_w * np.sin(proj_Z)])
            return phi_X @ phi_Z.T

        return _spectral_eval

    raise ValueError(f"Unsupported contract '{spec.contract}'")


def _rel_max_err(A: np.ndarray, B: np.ndarray) -> float:
    denom = max(1.0, float(np.max(np.abs(A))), float(np.max(np.abs(B))))
    return float(np.max(np.abs(A - B))) / denom


def verify_candidate(
    spec: KernelSpec, params: Optional[Dict[str, float]] = None
) -> VerificationReport:
    """
    Run Static AST Gate + Tier 0 + Tier 1 + Tier 2 Verification Ladder
    (arXiv:2610.10394 Sec. 3.2, Table 2 & Table 3).
    """
    # 0. Static AST Purity Check (skip only if raw_diagnostic is explicitly tested in canary test)
    if spec.contract != "raw_diagnostic":
        ast_ok, ast_err = verify_ast_purity(spec.source_code, spec.contract)
        if not ast_ok:
            return VerificationReport(
                passed=False, highest_tier=-1, failed_stage="static_ast", reason=ast_err
            )

    try:
        k_eval = build_kernel_evaluator(spec)
    except Exception as exc:
        return VerificationReport(
            passed=False, highest_tier=-1, failed_stage="compile", reason=str(exc)
        )

    rng = np.random.default_rng(20261039)

    # --- Tier 0: Execution, Multi-Dimension Trial Shapes, Finite Non-Degenerate Output ---
    for n_tr, m_tr, d_tr in [(6, 4, 6), (9, 5, 12), (12, 7, 24)]:
        X_tr = rng.uniform(0.0, 1.0, size=(n_tr, d_tr))
        Z_tr = rng.uniform(0.0, 1.0, size=(m_tr, d_tr))
        try:
            K_xx = k_eval(X_tr, X_tr, params)
            K_xz = k_eval(X_tr, Z_tr, params)
        except Exception as exc:
            return VerificationReport(
                passed=False,
                highest_tier=-1,
                failed_stage="tier0_exec",
                reason=f"Runtime failure at d={d_tr}: {exc}",
            )
        if K_xx.shape != (n_tr, n_tr) or K_xz.shape != (n_tr, m_tr):
            return VerificationReport(
                passed=False,
                highest_tier=-1,
                failed_stage="tier0_shape",
                reason=f"Invalid output shapes {K_xx.shape}, {K_xz.shape} at d={d_tr}",
            )
        if not (np.all(np.isfinite(K_xx)) and np.all(np.isfinite(K_xz))):
            return VerificationReport(
                passed=False,
                highest_tier=-1,
                failed_stage="tier0_finite",
                reason="Non-finite NaN/Inf entries in Gram matrix",
            )
        if float(np.trace(K_xx)) <= 1e-12:
            return VerificationReport(
                passed=False,
                highest_tier=-1,
                failed_stage="tier0_degenerate",
                reason="Zero/degenerate diagonal trace",
            )

    # --- Tier 1: Multi-Scale Symmetry & Positive Semidefiniteness (Eq. 8) ---
    X_base = rng.uniform(0.0, 1.0, size=(18, 24))
    max_sym = 0.0
    worst_eig = float("inf")
    for scale in (0.1, 1.0, 5.0):
        K_s = k_eval(scale * X_base, scale * X_base, params)
        sym_err = float(np.max(np.abs(K_s - K_s.T)))
        max_sym = max(max_sym, sym_err)
        eig_min = float(np.min(np.linalg.eigvalsh(0.5 * (K_s + K_s.T))))
        worst_eig = min(worst_eig, eig_min)
        if sym_err > 1e-8:
            return VerificationReport(
                passed=False,
                highest_tier=0,
                failed_stage="tier1_symmetry",
                reason=f"Symmetry violation {sym_err:.3e} > 1e-8 at scale {scale}",
                max_sym_error=max_sym,
                min_eigenvalue=worst_eig,
            )
        if eig_min < -1e-8:
            return VerificationReport(
                passed=False,
                highest_tier=0,
                failed_stage="tier1_psd",
                reason=f"Negative eigenvalue {eig_min:.3e} < -1e-8 at scale {scale}",
                max_sym_error=max_sym,
                min_eigenvalue=worst_eig,
            )

    # --- Tier 2: Five Metamorphic Cross-Call Consistency Relations (Eq. 9, Table 3) ---
    eps_meta = 1.1e-7
    X_m = rng.uniform(0.0, 1.0, size=(14, 24))
    Z_m = rng.uniform(0.0, 1.0, size=(9, 24))
    meta_errs: Dict[str, float] = {}

    # 1. Determinism
    K_det1 = k_eval(X_m, Z_m, params)
    K_det2 = k_eval(X_m, Z_m, params)
    meta_errs["determinism"] = _rel_max_err(K_det1, K_det2)

    # 2. Permutation Equivariance
    K_full = k_eval(X_m, X_m, params)
    perm = rng.permutation(X_m.shape[0])
    K_perm = k_eval(X_m[perm], X_m[perm], params)
    meta_errs["permutation"] = _rel_max_err(K_perm, K_full[np.ix_(perm, perm)])

    # 3. Subset Restriction
    sub_idx = np.array([0, 2, 5, 8, 11, 13])
    K_sub = k_eval(X_m[sub_idx], X_m[sub_idx], params)
    meta_errs["subset"] = _rel_max_err(K_sub, K_full[np.ix_(sub_idx, sub_idx)])

    # 4. Context Extension Invariance
    X_ext = np.vstack([X_m, rng.uniform(0.0, 1.0, size=(6, 24))])
    K_ext = k_eval(X_ext, X_ext, params)
    n_m = X_m.shape[0]
    meta_errs["extension"] = _rel_max_err(K_ext[:n_m, :n_m], K_full)

    # 5. Duplicate Point Consistency
    X_dup = np.vstack([X_m[0:1], X_m])
    K_dup = k_eval(X_dup, X_dup, params)
    dup_block_err = _rel_max_err(K_dup[1:, 1:], K_full)
    dup_self_err = abs(float(K_dup[0, 1]) - float(K_dup[0, 0])) / max(1.0, abs(float(K_dup[0, 0])))
    meta_errs["duplicate"] = max(dup_block_err, dup_self_err)

    for rel_name, err_val in meta_errs.items():
        if err_val > eps_meta:
            return VerificationReport(
                passed=False,
                highest_tier=1,
                failed_stage=f"tier2_{rel_name}",
                reason=f"Metamorphic '{rel_name}' relative error {err_val:.3e} > {eps_meta:.3e}",
                max_sym_error=max_sym,
                min_eigenvalue=worst_eig,
                metamorphic_errors=meta_errs,
            )

    return VerificationReport(
        passed=True,
        highest_tier=2,
        max_sym_error=max_sym,
        min_eigenvalue=worst_eig,
        metamorphic_errors=meta_errs,
    )
