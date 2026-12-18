"""Supervised & Hybrid Unsupervised-Augmented Multi-Label Classifiers with leak-free OOF threshold tuning."""

from __future__ import annotations

from typing import Callable, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.model_selection import StratifiedKFold
from xgboost import XGBClassifier

from .metrics import compute_multilabel_metrics
from .preprocessing import EVMFeaturePreprocessor, FeatureMode, MinorityTabularAugmenter
from .schema import EXPLOIT_PATTERNS_10
from .unsupervised import UnsupervisedFeatureAugmenter


class HeuristicExploitBaseline:
    """Domain rule-based heuristic baseline using raw structural EVM trace thresholds."""

    def fit(self, df: pd.DataFrame, Y: np.ndarray) -> "HeuristicExploitBaseline":
        return self

    def predict_proba(self, df: pd.DataFrame) -> np.ndarray:
        n = len(df)
        probs = np.full((n, len(EXPLOIT_PATTERNS_10)), 0.08, dtype=float)
        idx = {name: i for i, name in enumerate(EXPLOIT_PATTERNS_10)}

        probs[:, idx["Flash Loan"]] = np.where(
            (df["flash_loan_sig_count"] > 0) | (df["has_large_borrow_repay"] == 1), 0.78, 0.08
        )
        probs[:, idx["Reentrancy"]] = np.where(df["recursive_call_detected"] == 1, 0.76, 0.07)
        probs[:, idx["Oracle Manipulation"]] = np.where(
            (df["has_price_oracle_before_swap"] == 1) & (df["swap_sig_count"] > 0), 0.74, 0.10
        )
        probs[:, idx["Access Control"]] = np.where(df["admin_sig_count"] > 0, 0.65, 0.10)
        probs[:, idx["Arithmetic Overflow"]] = np.where(df["balance_change_magnitude"] > df["balance_change_magnitude"].median() * 3, 0.58, 0.09)
        probs[:, idx["Front-Running"]] = np.where((df["swap_sig_count"] > 2) & (df["reverted_calls_count"] > 0), 0.60, 0.09)
        probs[:, idx["Delegatecall Injection"]] = np.where(df["delegatecall_count"] > 1, 0.72, 0.06)
        probs[:, idx["Self-Destruct"]] = np.where(df["selfdestruct_count"] > 0, 0.80, 0.05)
        probs[:, idx["Logic Error"]] = np.where(df["sstore_count"] > df["sstore_count"].median(), 0.52, 0.14)
        probs[:, idx["Bridge Exploit"]] = np.where((df["unique_addresses_called"] > 10) & (df["admin_sig_count"] > 0), 0.56, 0.09)
        return probs


def _tune_per_class_thresholds_oof(
    X: np.ndarray,
    Y: np.ndarray,
    estimator_factory: Callable[[int, float], BaseEstimator],
    random_state: int = 42,
) -> np.ndarray:
    """Tune per-label decision thresholds strictly via internal 3-fold OOF on training data."""
    n_classes = Y.shape[1]
    thresholds = np.full(n_classes, 0.40, dtype=float)
    grid = np.round(np.arange(0.20, 0.76, 0.05), 2)

    for j in range(n_classes):
        yj = Y[:, j]
        n_pos = int(yj.sum())
        n_neg = int(len(yj) - n_pos)
        if n_pos < 3 or n_neg < 3:
            continue
        n_splits = min(3, n_pos, n_neg)
        skf = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=random_state + j)
        oof_prob = np.zeros(len(yj), dtype=float)
        spw = float(n_neg) / float(max(n_pos, 1))
        for tr, va in skf.split(X, yj):
            clf = estimator_factory(j, spw)
            clf.fit(X[tr], yj[tr])
            oof_prob[va] = clf.predict_proba(X[va])[:, 1]
        best_t = 0.40
        best_f1 = -1.0
        for t in grid:
            score = float(f1_score(yj, (oof_prob >= t).astype(int), zero_division=0))
            if score > best_f1 or (abs(score - best_f1) < 1e-9 and abs(t - 0.40) < abs(best_t - 0.40)):
                best_f1 = score
                best_t = float(t)
        thresholds[j] = best_t
    return thresholds


def _fit_ovr_models(
    X: np.ndarray,
    Y: np.ndarray,
    estimator_factory: Callable[[int, float], BaseEstimator],
) -> List[Optional[BaseEstimator]]:
    models: List[Optional[BaseEstimator]] = []
    for j in range(Y.shape[1]):
        yj = Y[:, j]
        n_pos = int(yj.sum())
        n_neg = int(len(yj) - n_pos)
        if n_pos == 0 or n_neg == 0:
            models.append(None)
            continue
        spw = float(n_neg) / float(max(n_pos, 1))
        clf = estimator_factory(j, spw)
        clf.fit(X, yj)
        models.append(clf)
    return models


def _predict_ovr_proba(models: List[Optional[BaseEstimator]], X: np.ndarray, Y_fallback: Optional[np.ndarray] = None) -> np.ndarray:
    probs = np.zeros((len(X), len(models)), dtype=float)
    for j, clf in enumerate(models):
        if clf is None:
            probs[:, j] = 0.0
        else:
            probs[:, j] = clf.predict_proba(X)[:, 1]
    return probs


class HybridUnsupervisedXGBoost:
    """Two-stage Hybrid Unsupervised Representation + OvR XGBoost Multi-Label Classifier.

    Inside fit(X_train_df, Y_train) ONLY:
      1. Optional minority-class tabular augmentation (Chale & Bastian 2022; Zouhri & Idri 2024).
      2. Leak-free EVMFeaturePreprocessor (log1p + RobustScaler).
      3. Leak-free UnsupervisedFeatureAugmenter (PCA + BIC-GMM posteriors + IsolationForest score).
      4. Internal 3-fold OOF per-class threshold calibration + OvR regularized XGBoost ensemble.
    """

    def __init__(
        self,
        feature_mode: FeatureMode = "non_volatile_26",
        use_unsupervised_features: bool = True,
        use_train_augmentation: bool = False,
        min_class_support: int = 20,
        tune_thresholds: bool = True,
        random_state: int = 42,
    ) -> None:
        self.feature_mode = feature_mode
        self.use_unsupervised_features = use_unsupervised_features
        self.use_train_augmentation = use_train_augmentation
        self.min_class_support = min_class_support
        self.tune_thresholds = tune_thresholds
        self.random_state = random_state

    def _make_xgb(self, j: int, spw: float) -> XGBClassifier:
        return XGBClassifier(
            n_estimators=300,
            max_depth=3,
            learning_rate=0.05,
            subsample=0.7,
            colsample_bytree=0.7,
            reg_alpha=1.0,
            reg_lambda=1.0,
            scale_pos_weight=spw,
            eval_metric="logloss",
            random_state=self.random_state + j,
            n_jobs=4,
        )

    def fit(self, df_train: pd.DataFrame, Y_train: np.ndarray) -> "HybridUnsupervisedXGBoost":
        self.preprocessor_ = EVMFeaturePreprocessor(feature_mode=self.feature_mode)
        cols = list(self.preprocessor_.fit(df_train).feature_names_in_)

        if self.use_train_augmentation:
            aug = MinorityTabularAugmenter(
                min_class_support=self.min_class_support,
                random_state=self.random_state,
            )
            df_fit, Y_fit, self.syn_mask_ = aug.augment(df_train, Y_train, feature_cols=cols)
        else:
            df_fit, Y_fit = df_train, Y_train
            self.syn_mask_ = pd.Series([False] * len(df_train))

        X_scaled = self.preprocessor_.fit_transform(df_fit)
        if self.use_unsupervised_features:
            self.unsup_ = UnsupervisedFeatureAugmenter(random_state=self.random_state)
            X_unsup = self.unsup_.fit_transform(X_scaled)
            X_full = np.hstack([X_scaled, X_unsup])
            self.feature_names_ = cols + self.unsup_.get_feature_names_out()
        else:
            self.unsup_ = None
            X_full = X_scaled
            self.feature_names_ = cols

        if self.tune_thresholds:
            self.thresholds_ = _tune_per_class_thresholds_oof(
                X_full, Y_fit, self._make_xgb, random_state=self.random_state
            )
        else:
            self.thresholds_ = np.full(Y_fit.shape[1], 0.40, dtype=float)

        self.models_ = _fit_ovr_models(X_full, Y_fit, self._make_xgb)
        return self

    def transform_features(self, df: pd.DataFrame) -> np.ndarray:
        X_scaled = self.preprocessor_.transform(df)
        if self.unsup_ is not None:
            return np.hstack([X_scaled, self.unsup_.transform(X_scaled)])
        return X_scaled

    def predict_proba(self, df: pd.DataFrame) -> np.ndarray:
        X_full = self.transform_features(df)
        return _predict_ovr_proba(self.models_, X_full)

    def feature_importances(self) -> pd.DataFrame:
        importances = np.zeros(len(self.feature_names_), dtype=float)
        count = 0
        for m in self.models_:
            if m is not None and hasattr(m, "feature_importances_"):
                importances += m.feature_importances_
                count += 1
        if count:
            importances /= float(count)
        return (
            pd.DataFrame({"feature": self.feature_names_, "mean_gain_importance": importances})
            .sort_values("mean_gain_importance", ascending=False)
            .reset_index(drop=True)
        )


def run_supervised_benchmark(
    df: pd.DataFrame,
    splits: List[Tuple[np.ndarray, np.ndarray]],
    feature_mode: FeatureMode = "non_volatile_26",
    random_state: int = 42,
) -> Dict[str, object]:
    """Evaluate all 6 Thesis 2 supervised/hybrid baselines across identical leak-free splits."""
    Y_all = df[list(EXPLOIT_PATTERNS_10)].to_numpy(dtype=int)

    model_specs = [
        "Rule-Based Heuristic",
        "OvR Logistic Regression",
        "OvR Random Forest",
        "OvR HistGradientBoosting",
        "OvR XGBoost (Supervised)",
        "Hybrid Unsupervised + XGBoost (Real)",
        "Hybrid Unsupervised + XGBoost (Real+Aug)",
    ]

    oof_probs: Dict[str, np.ndarray] = {m: np.zeros_like(Y_all, dtype=float) for m in model_specs}
    oof_covered = np.zeros(len(df), dtype=bool)
    last_hybrid_model: Optional[HybridUnsupervisedXGBoost] = None

    for fold_i, (tr_idx, te_idx) in enumerate(splits):
        df_tr = df.iloc[tr_idx].reset_index(drop=True)
        df_te = df.iloc[te_idx].reset_index(drop=True)
        Y_tr = Y_all[tr_idx]
        oof_covered[te_idx] = True

        # 1. Heuristic
        heur = HeuristicExploitBaseline().fit(df_tr, Y_tr)
        oof_probs["Rule-Based Heuristic"][te_idx] = heur.predict_proba(df_te)

        # Shared leak-free preprocessing for standard supervised baselines
        prep = EVMFeaturePreprocessor(feature_mode=feature_mode)
        X_tr = prep.fit_transform(df_tr)
        X_te = prep.transform(df_te)

        # 2. Logistic Regression (Discriminative linear baseline)
        lr_models = _fit_ovr_models(
            X_tr, Y_tr,
            lambda j, spw: LogisticRegression(max_iter=1500, class_weight="balanced", C=0.5, random_state=random_state + j),
        )
        oof_probs["OvR Logistic Regression"][te_idx] = _predict_ovr_proba(lr_models, X_te)

        # 3. Random Forest
        rf_models = _fit_ovr_models(
            X_tr, Y_tr,
            lambda j, spw: RandomForestClassifier(n_estimators=200, max_depth=6, class_weight="balanced", random_state=random_state + j, n_jobs=1),
        )
        oof_probs["OvR Random Forest"][te_idx] = _predict_ovr_proba(rf_models, X_te)

        # 4. HistGradientBoosting (LightGBM-equivalent histogram GBDT)
        hgb_models = _fit_ovr_models(
            X_tr, Y_tr,
            lambda j, spw: HistGradientBoostingClassifier(max_iter=150, max_depth=3, learning_rate=0.05, l2_regularization=1.0, class_weight="balanced", random_state=random_state + j),
        )
        oof_probs["OvR HistGradientBoosting"][te_idx] = _predict_ovr_proba(hgb_models, X_te)

        # 5. OvR XGBoost (Supervised only)
        xgb_only = HybridUnsupervisedXGBoost(
            feature_mode=feature_mode,
            use_unsupervised_features=False,
            use_train_augmentation=False,
            tune_thresholds=False,
            random_state=random_state + fold_i,
        ).fit(df_tr, Y_tr)
        oof_probs["OvR XGBoost (Supervised)"][te_idx] = xgb_only.predict_proba(df_te)

        # 6. Hybrid Unsupervised + XGBoost (Real only)
        hyb_real = HybridUnsupervisedXGBoost(
            feature_mode=feature_mode,
            use_unsupervised_features=True,
            use_train_augmentation=False,
            tune_thresholds=False,
            random_state=random_state + fold_i,
        ).fit(df_tr, Y_tr)
        oof_probs["Hybrid Unsupervised + XGBoost (Real)"][te_idx] = hyb_real.predict_proba(df_te)

        # 7. Hybrid Unsupervised + XGBoost (Real + Train-Only Minority Augmentation)
        hyb_aug = HybridUnsupervisedXGBoost(
            feature_mode=feature_mode,
            use_unsupervised_features=True,
            use_train_augmentation=True,
            min_class_support=22,
            tune_thresholds=False,
            random_state=random_state + fold_i,
        ).fit(df_tr, Y_tr)
        oof_probs["Hybrid Unsupervised + XGBoost (Real+Aug)"][te_idx] = hyb_aug.predict_proba(df_te)
        last_hybrid_model = hyb_aug

    eval_mask = oof_covered
    Y_eval = Y_all[eval_mask]
    summary_rows = []
    per_class_map: Dict[str, pd.DataFrame] = {}

    for name in model_specs:
        probs_eval = oof_probs[name][eval_mask]
        res = compute_multilabel_metrics(Y_eval, probs_eval, thresholds=0.40)
        row = {"model": name, **res["summary"]}
        summary_rows.append(row)
        per_class_map[name] = res["per_class"]

    return {
        "summary_table": pd.DataFrame(summary_rows),
        "per_class_map": per_class_map,
        "oof_probs": oof_probs,
        "eval_mask": eval_mask,
        "feature_importances": last_hybrid_model.feature_importances() if last_hybrid_model else pd.DataFrame(),
    }
