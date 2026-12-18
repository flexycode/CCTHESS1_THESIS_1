"""Leak-free EVM trace feature preprocessing, collinearity inspection, and train-only augmentation."""

from __future__ import annotations

from typing import Dict, List, Literal, Optional, Tuple

import numpy as np
import pandas as pd
from scipy.stats import ks_2samp
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import RobustScaler

from .schema import (
    BINARY_FEATURE_COLS,
    EXPLOIT_PATTERNS_10,
    EXTRACTED_FEATURES_28,
    NON_VOLATILE_FEATURES_26,
    STRUCTURAL_FEATURES_25,
)

FeatureMode = Literal["structural_25", "non_volatile_26", "full_28"]


def resolve_feature_columns(mode: FeatureMode = "non_volatile_26") -> List[str]:
    """Return the exact ordered feature list for a given ablation mode."""
    if mode == "structural_25":
        return list(STRUCTURAL_FEATURES_25)
    if mode == "non_volatile_26":
        return list(NON_VOLATILE_FEATURES_26)
    if mode == "full_28":
        return list(EXTRACTED_FEATURES_28)
    raise ValueError(f"Unsupported feature_mode: {mode}")


class EVMFeaturePreprocessor(BaseEstimator, TransformerMixin):
    """Leak-free preprocessor for EVM execution-trace vectors.

    Applies log1p stabilization to right-skewed non-negative counts/gas features
    and fits RobustScaler (median/IQR) strictly on training data so distance-based
    unsupervised clustering (GMM, HDBSCAN, K-Means, PCA) and linear baselines are
    unaffected by extreme gas/balance outliers without transductive test leakage.
    """

    def __init__(
        self,
        feature_mode: FeatureMode = "non_volatile_26",
        apply_log1p: bool = True,
    ) -> None:
        self.feature_mode = feature_mode
        self.apply_log1p = apply_log1p

    def fit(self, X: pd.DataFrame, y: Optional[np.ndarray] = None) -> "EVMFeaturePreprocessor":
        self.feature_names_in_: List[str] = resolve_feature_columns(self.feature_mode)
        X_sub = X[self.feature_names_in_].copy()
        self.medians_: pd.Series = X_sub.median(numeric_only=True)
        X_imp = X_sub.fillna(self.medians_)

        self.log1p_cols_: List[str] = [
            c for c in self.feature_names_in_
            if c not in BINARY_FEATURE_COLS and c != "chain_id" and c != "loss_amount_log"
        ]
        X_t = self._apply_log(X_imp)

        self.scale_cols_: List[str] = [
            c for c in self.feature_names_in_ if c not in BINARY_FEATURE_COLS
        ]
        self.binary_cols_: List[str] = [
            c for c in self.feature_names_in_ if c in BINARY_FEATURE_COLS
        ]
        self.scaler_ = RobustScaler()
        if self.scale_cols_:
            self.scaler_.fit(X_t[self.scale_cols_].to_numpy(dtype=float))
        return self

    def transform(self, X: pd.DataFrame) -> np.ndarray:
        X_sub = X[self.feature_names_in_].copy().fillna(self.medians_)
        X_t = self._apply_log(X_sub)
        if self.scale_cols_:
            scaled = self.scaler_.transform(X_t[self.scale_cols_].to_numpy(dtype=float))
            X_t.loc[:, self.scale_cols_] = scaled
        return X_t[self.feature_names_in_].to_numpy(dtype=float)

    def _apply_log(self, df: pd.DataFrame) -> pd.DataFrame:
        out = df.astype(float).copy()
        if self.apply_log1p:
            for col in self.log1p_cols_:
                out[col] = np.log1p(np.clip(out[col].to_numpy(dtype=float), a_min=0.0, a_max=None))
        return out

    def get_feature_names_out(self) -> List[str]:
        return list(self.feature_names_in_)


def collinearity_report(
    X: pd.DataFrame,
    feature_mode: FeatureMode = "non_volatile_26",
    threshold: float = 0.85,
) -> pd.DataFrame:
    """Identify highly correlated feature pairs (adapted from Demo_3 Part 7)."""
    cols = resolve_feature_columns(feature_mode)
    corr = X[cols].corr(numeric_only=True).abs()
    pairs = []
    for i in range(len(cols)):
        for j in range(i + 1, len(cols)):
            val = float(corr.iloc[i, j])
            if np.isfinite(val) and val >= threshold:
                pairs.append({"feature_a": cols[i], "feature_b": cols[j], "abs_pearson_r": round(val, 4)})
    return pd.DataFrame(pairs, columns=["feature_a", "feature_b", "abs_pearson_r"])


class MinorityTabularAugmenter:
    """Train-fold-only minority-class tabular augmentation (Chale & Bastian 2022; Zouhri & Idri 2024).

    Generates synthetic minority-class EVM trace rows strictly within a training
    partition using SMOTE-style k-NN convex interpolation in raw feature space,
    rounding integer count columns and thresholding binary flags. Validation and
    test partitions NEVER pass through this augmenter.
    """

    def __init__(
        self,
        min_class_support: int = 20,
        k_neighbors: int = 3,
        max_synthetic_ratio: float = 0.8,
        random_state: int = 42,
    ) -> None:
        self.min_class_support = min_class_support
        self.k_neighbors = k_neighbors
        self.max_synthetic_ratio = max_synthetic_ratio
        self.random_state = random_state

    def augment(
        self,
        X_train: pd.DataFrame,
        Y_train: np.ndarray,
        feature_cols: Optional[List[str]] = None,
    ) -> Tuple[pd.DataFrame, np.ndarray, pd.Series]:
        cols = feature_cols or list(EXTRACTED_FEATURES_28)
        rng = np.random.default_rng(self.random_state)

        X_num = X_train[cols].to_numpy(dtype=float)
        n_real = len(X_train)
        max_syn = int(n_real * self.max_synthetic_ratio)

        syn_X_rows: List[np.ndarray] = []
        syn_Y_rows: List[np.ndarray] = []

        integer_cols = {
            c for c in cols if c not in ("gas_per_internal_txn", "call_value_total",
                                         "balance_change_magnitude", "cross_contract_call_ratio",
                                         "loss_amount_log")
        }

        for j in range(Y_train.shape[1]):
            pos_idx = np.where(Y_train[:, j] == 1)[0]
            n_pos = len(pos_idx)
            if n_pos < 2 or n_pos >= self.min_class_support:
                continue
            needed = self.min_class_support - n_pos
            k = min(self.k_neighbors, n_pos - 1)
            nn = NearestNeighbors(n_neighbors=k + 1)
            nn.fit(X_num[pos_idx])
            neigh_indices = nn.kneighbors(X_num[pos_idx], return_distance=False)[:, 1:]

            for _ in range(needed):
                if len(syn_X_rows) >= max_syn:
                    break
                anchor_pos = int(rng.integers(0, n_pos))
                anchor_global = pos_idx[anchor_pos]
                partner_local = int(rng.choice(neigh_indices[anchor_pos]))
                partner_global = pos_idx[partner_local]
                alpha = float(rng.uniform(0.15, 0.85))
                x_new = X_num[anchor_global] + alpha * (X_num[partner_global] - X_num[anchor_global])

                for col_i, cname in enumerate(cols):
                    if cname in BINARY_FEATURE_COLS:
                        x_new[col_i] = 1.0 if x_new[col_i] >= 0.5 else 0.0
                    elif cname in integer_cols:
                        x_new[col_i] = float(max(0, int(round(x_new[col_i]))))
                    elif cname == "cross_contract_call_ratio":
                        x_new[col_i] = float(np.clip(x_new[col_i], 0.0, 1.0))
                    else:
                        x_new[col_i] = float(max(0.0, x_new[col_i]))

                # Preserve exact anchor multi-label vector (conservative label fidelity)
                y_new = Y_train[anchor_global].copy()
                syn_X_rows.append(x_new)
                syn_Y_rows.append(y_new)

        is_syn_flag = pd.Series(
            [False] * n_real + [True] * len(syn_X_rows),
            name="is_augmented_synthetic",
        )
        if not syn_X_rows:
            return X_train.copy(), Y_train.copy(), is_syn_flag

        syn_df = pd.DataFrame(np.vstack(syn_X_rows), columns=cols)
        # Preserve any non-feature metadata columns as marked synthetic placeholders
        out_df = pd.concat([X_train[cols].reset_index(drop=True), syn_df], ignore_index=True)
        out_Y = np.vstack([Y_train, np.vstack(syn_Y_rows)])
        return out_df, out_Y, is_syn_flag


def synthetic_fidelity_report(
    X_real: pd.DataFrame,
    X_syn: pd.DataFrame,
    feature_cols: Optional[List[str]] = None,
) -> pd.DataFrame:
    """Two-sample KS distribution audit comparing synthetic vs. real training rows (Wolf et al. 2024)."""
    cols = feature_cols or list(NON_VOLATILE_FEATURES_26)
    rows = []
    for c in cols:
        if len(X_syn) == 0:
            rows.append({"feature": c, "ks_stat": 0.0, "p_value": 1.0})
            continue
        res = ks_2samp(X_real[c].to_numpy(dtype=float), X_syn[c].to_numpy(dtype=float))
        rows.append({
            "feature": c,
            "ks_stat": round(float(res.statistic), 4),
            "p_value": round(float(res.pvalue), 4),
        })
    return pd.DataFrame(rows)
