"""Unsupervised exploit discovery suite (GMM, HDBSCAN, Hierarchical, KMeans, DBSCAN, IsolationForest, PCA, Association Rules)."""

from __future__ import annotations

import itertools
from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.cluster import HDBSCAN, AgglomerativeClustering, DBSCAN, KMeans
from sklearn.decomposition import PCA
from sklearn.ensemble import IsolationForest
from sklearn.metrics import silhouette_score
from sklearn.mixture import GaussianMixture
from sklearn.neighbors import NearestNeighbors

from .metrics import compute_unsupervised_metrics
from .schema import EXPLOIT_PATTERNS_10


class UnsupervisedFeatureAugmenter(BaseEstimator, TransformerMixin):
    """Leak-free Stage 1 unsupervised representation extractor.

    Fits PCA, BIC-selected Gaussian Mixture Model (soft posteriors capturing
    overlapping multi-label exploit mechanics), and Isolation Forest (zero-day
    structural anomaly score) strictly on X_train before transforming train/test.
    """

    def __init__(
        self,
        n_pca_components: int = 8,
        gmm_k_candidates: Tuple[int, ...] = (4, 5, 6, 8, 10),
        contamination: float = 0.08,
        random_state: int = 42,
    ) -> None:
        self.n_pca_components = n_pca_components
        self.gmm_k_candidates = gmm_k_candidates
        self.contamination = contamination
        self.random_state = random_state

    def fit(self, X: np.ndarray, y: Optional[np.ndarray] = None) -> "UnsupervisedFeatureAugmenter":
        n_comp = min(self.n_pca_components, X.shape[1], max(2, X.shape[0] - 1))
        self.pca_ = PCA(n_components=n_comp, random_state=self.random_state)
        X_pca = self.pca_.fit_transform(X)

        best_bic = float("inf")
        best_gmm = None
        for k in self.gmm_k_candidates:
            if k >= X_pca.shape[0]:
                continue
            for cov_type in ("diag", "full"):
                gmm = GaussianMixture(
                    n_components=k,
                    covariance_type=cov_type,
                    reg_covar=1e-4,
                    n_init=3,
                    random_state=self.random_state,
                )
                gmm.fit(X_pca)
                bic = float(gmm.bic(X_pca))
                if bic < best_bic:
                    best_bic = bic
                    best_gmm = gmm
        if best_gmm is None:
            best_gmm = GaussianMixture(
                n_components=min(4, max(2, X_pca.shape[0] // 5)),
                covariance_type="diag",
                reg_covar=1e-4,
                random_state=self.random_state,
            ).fit(X_pca)
        self.gmm_ = best_gmm
        self.best_bic_ = best_bic

        self.iso_ = IsolationForest(
            n_estimators=200,
            contamination=self.contamination,
            random_state=self.random_state,
        )
        self.iso_.fit(X_pca)
        return self

    def transform(self, X: np.ndarray) -> np.ndarray:
        X_pca = self.pca_.transform(X)
        gmm_probs = self.gmm_.predict_proba(X_pca)
        # Higher anomaly_severity = more anomalous / potential zero-day footprint
        iso_severity = (-self.iso_.decision_function(X_pca)).reshape(-1, 1)
        return np.hstack([X_pca[:, : min(4, X_pca.shape[1])], gmm_probs, iso_severity])

    def get_feature_names_out(self) -> List[str]:
        n_p = min(4, self.pca_.n_components_)
        names = [f"unsup_pca_{i+1}" for i in range(n_p)]
        names += [f"unsup_gmm_prob_{k}" for k in range(self.gmm_.n_components)]
        names.append("unsup_iso_anomaly")
        return names


class UnsupervisedExploitSuite:
    """Benchmarks 5 clustering algorithms + Isolation Forest without transductive leakage."""

    def __init__(self, random_state: int = 42) -> None:
        self.random_state = random_state

    def fit_evaluate(
        self,
        X_train: np.ndarray,
        X_test: np.ndarray,
        Y_train: Optional[np.ndarray] = None,
        Y_test: Optional[np.ndarray] = None,
    ) -> Dict[str, object]:
        # 1. PCA projection fitted strictly on X_train
        n_pca = min(10, X_train.shape[1], max(2, X_train.shape[0] - 1))
        self.pca_ = PCA(n_components=n_pca, random_state=self.random_state)
        Z_train = self.pca_.fit_transform(X_train)
        Z_test = self.pca_.transform(X_test)

        # 2. K-Means k-sweep on X_train only (Demo_4 & Demo_5)
        k_sweep = []
        best_k = 4
        best_sil = -1.0
        for k in range(2, min(11, max(3, len(X_train) // 4))):
            km = KMeans(n_clusters=k, n_init=10, random_state=self.random_state)
            lbl = km.fit_predict(Z_train)
            sil = float(silhouette_score(Z_train, lbl))
            k_sweep.append({"k": k, "inertia": round(float(km.inertia_), 2), "train_silhouette": round(sil, 4)})
            if sil > best_sil:
                best_sil = sil
                best_k = k

        kmeans = KMeans(n_clusters=best_k, n_init=10, random_state=self.random_state).fit(Z_train)
        km_train = kmeans.labels_
        km_test = kmeans.predict(Z_test)

        # 3. Gaussian Mixture Model (BIC-selected) -> inductive predict on Z_test
        aug = UnsupervisedFeatureAugmenter(n_pca_components=n_pca, random_state=self.random_state).fit(X_train)
        gmm_train = aug.gmm_.predict(aug.pca_.transform(X_train))
        gmm_test = aug.gmm_.predict(aug.pca_.transform(X_test))

        # 4. Hierarchical (Ward) on Z_train; nearest-centroid assignment to Z_test
        agg = AgglomerativeClustering(n_clusters=best_k, linkage="ward")
        agg_train = agg.fit_predict(Z_train)
        agg_centroids = np.vstack([Z_train[agg_train == c].mean(axis=0) for c in np.unique(agg_train)])
        nn_agg = NearestNeighbors(n_neighbors=1).fit(agg_centroids)
        agg_test = nn_agg.kneighbors(Z_test, return_distance=False).ravel()

        # 5. DBSCAN (adaptive k-distance eps on Z_train); nearest-core inductive projection
        k_nn = min(4, max(2, len(Z_train) - 1))
        dists = np.sort(NearestNeighbors(n_neighbors=k_nn).fit(Z_train).kneighbors(Z_train)[0][:, -1])
        eps_val = float(np.percentile(dists, 52))
        db = DBSCAN(eps=max(eps_val, 0.25), min_samples=max(3, min(4, len(Z_train) // 24)))
        db_train = db.fit_predict(Z_train)
        db_test = self._inductive_density_predict(Z_train, db_train, Z_test, max_dist=max(eps_val, 0.25))

        # 6. HDBSCAN (density-based hierarchical, discovers variable-density clusters + outliers)
        min_cs = max(4, min(6, len(Z_train) // 18))
        hdb = HDBSCAN(min_cluster_size=min_cs, min_samples=3, copy=True)
        hdb_train = hdb.fit_predict(Z_train)
        hdb_test = self._inductive_density_predict(Z_train, hdb_train, Z_test, max_dist=float(np.percentile(dists, 80)))

        models = {
            f"K-Means (k={best_k})": (km_train, km_test),
            f"GMM (k={aug.gmm_.n_components}, BIC)": (gmm_train, gmm_test),
            f"Hierarchical Ward (k={best_k})": (agg_train, agg_test),
            "DBSCAN": (db_train, db_test),
            "HDBSCAN": (hdb_train, hdb_test),
        }

        rows = []
        for name, (tr_lbl, te_lbl) in models.items():
            tr_m = compute_unsupervised_metrics(Z_train, tr_lbl, Y_train)
            te_m = compute_unsupervised_metrics(Z_test, te_lbl, Y_test)
            rows.append({
                "algorithm": name,
                "train_clusters": tr_m["n_clusters"],
                "train_silhouette": tr_m["silhouette"],
                "train_dbi": tr_m["davies_bouldin"],
                "test_noise_frac": te_m["noise_fraction"],
                "test_silhouette": te_m["silhouette"],
                "test_dbi": te_m["davies_bouldin"],
                "test_ari": te_m["ari"],
                "test_nmi": te_m["nmi"],
                "test_purity": te_m["hungarian_purity"],
            })

        # 7. Isolation Forest novelty score summary
        iso_train_scores = -aug.iso_.decision_function(aug.pca_.transform(X_train))
        iso_test_scores = -aug.iso_.decision_function(aug.pca_.transform(X_test))

        return {
            "benchmark_table": pd.DataFrame(rows),
            "k_sweep": pd.DataFrame(k_sweep),
            "pca_2d_train": Z_train[:, :2],
            "pca_2d_test": Z_test[:, :2],
            "pca_explained_variance_ratio": [round(float(v), 4) for v in self.pca_.explained_variance_ratio_],
            "gmm_test_labels": gmm_test,
            "hdbscan_test_labels": hdb_test,
            "kmeans_test_labels": km_test,
            "iso_train_mean_severity": round(float(np.mean(iso_train_scores)), 4),
            "iso_test_mean_severity": round(float(np.mean(iso_test_scores)), 4),
            "iso_test_scores": iso_test_scores,
            "Z_train": Z_train,
            "agg_linkage_data": Z_train,
        }

    @staticmethod
    def _inductive_density_predict(
        Z_train: np.ndarray,
        train_labels: np.ndarray,
        Z_test: np.ndarray,
        max_dist: float,
    ) -> np.ndarray:
        non_noise = np.where(train_labels != -1)[0]
        if len(non_noise) == 0:
            return np.full(len(Z_test), -1, dtype=int)
        nn = NearestNeighbors(n_neighbors=1).fit(Z_train[non_noise])
        d, idx = nn.kneighbors(Z_test)
        preds = train_labels[non_noise[idx.ravel()]].copy()
        preds[d.ravel() > max_dist * 1.35] = -1
        return preds


def mine_cooccurrence_rules(
    df: pd.DataFrame,
    min_support: float = 0.08,
    min_confidence: float = 0.50,
    min_lift: float = 1.25,
) -> pd.DataFrame:
    """Association rule mining across binary structural trace indicators and exploit patterns (Demo_4 Part 2)."""
    item_cols: Dict[str, pd.Series] = {
        "flag:flash_loan_sig": (df["flash_loan_sig_count"] > 0),
        "flag:large_borrow_repay": (df["has_large_borrow_repay"] == 1),
        "flag:oracle_before_swap": (df["has_price_oracle_before_swap"] == 1),
        "flag:recursive_call": (df["recursive_call_detected"] == 1),
        "flag:delegatecall": (df["delegatecall_count"] > 0),
        "flag:selfdestruct": (df["selfdestruct_count"] > 0),
        "flag:admin_sig": (df["admin_sig_count"] > 0),
    }
    for pat in EXPLOIT_PATTERNS_10:
        item_cols[f"pattern:{pat}"] = (df[pat] == 1)

    mat = pd.DataFrame({k: v.astype(bool) for k, v in item_cols.items()})
    n = float(len(mat))
    rules = []
    supports = {c: float(mat[c].sum()) / n for c in mat.columns}
    flag_cols = [c for c in mat.columns if c.startswith("flag:")]
    pat_cols = [c for c in mat.columns if c.startswith("pattern:")]

    # Structural flag -> Exploit pattern + Pattern <-> Pattern co-occurrence
    candidate_pairs = list(itertools.product(flag_cols, pat_cols)) + [
        (a, b) for a, b in itertools.permutations(pat_cols, 2)
    ]
    for a, b in candidate_pairs:
        sup_ab = float((mat[a] & mat[b]).sum()) / n
        if sup_ab < min_support or supports[a] == 0 or supports[b] == 0:
            continue
        conf = sup_ab / supports[a]
        lift = conf / supports[b]
        if conf >= min_confidence and lift >= min_lift:
            rules.append({
                "antecedent": a,
                "consequent": b,
                "support": round(sup_ab, 4),
                "confidence": round(conf, 4),
                "lift": round(lift, 3),
            })

    out = pd.DataFrame(rules, columns=["antecedent", "consequent", "support", "confidence", "lift"])
    if len(out):
        out = out.sort_values(["lift", "confidence", "support"], ascending=False).reset_index(drop=True)
    return out
