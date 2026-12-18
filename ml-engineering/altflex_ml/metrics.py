"""Multi-metric evaluation suite for multi-label classification and unsupervised clustering."""

from __future__ import annotations

from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment
from sklearn.metrics import (
    adjusted_rand_score,
    average_precision_score,
    brier_score_loss,
    calinski_harabasz_score,
    confusion_matrix,
    davies_bouldin_score,
    f1_score,
    hamming_loss,
    matthews_corrcoef,
    normalized_mutual_info_score,
    precision_score,
    recall_score,
    roc_auc_score,
    silhouette_score,
)

from .schema import EXPLOIT_PATTERNS_10


def _safe_auc(fn, y_true_col: np.ndarray, y_prob_col: np.ndarray) -> float:
    if len(np.unique(y_true_col)) < 2:
        return float("nan")
    return float(fn(y_true_col, y_prob_col))


def compute_multilabel_metrics(
    y_true: np.ndarray,
    y_prob: np.ndarray,
    thresholds: Optional[np.ndarray | float] = 0.40,
    class_names: Tuple[str, ...] = EXPLOIT_PATTERNS_10,
) -> Dict[str, object]:
    """Compute the full Thesis 2 imbalance-aware multi-label metric suite."""
    thr = np.full(y_true.shape[1], float(thresholds)) if isinstance(thresholds, (int, float)) else np.asarray(thresholds, dtype=float)
    y_pred = (y_prob >= thr).astype(int)

    per_class_rows: List[Dict[str, object]] = []
    pr_aucs, roc_aucs, mccs, briers = [], [], [], []

    for j, name in enumerate(class_names):
        yt = y_true[:, j]
        yp = y_pred[:, j]
        yprob = np.clip(y_prob[:, j], 1e-7, 1.0 - 1e-7)

        tn, fp, fn, tp = confusion_matrix(yt, yp, labels=[0, 1]).ravel()
        prec = float(precision_score(yt, yp, zero_division=0))
        rec = float(recall_score(yt, yp, zero_division=0))
        f1 = float(f1_score(yt, yp, zero_division=0))
        acc = float((tp + tn) / max(len(yt), 1))
        mcc = float(matthews_corrcoef(yt, yp)) if (len(np.unique(yt)) > 1 and len(np.unique(yp)) > 1) else 0.0
        pr_auc = _safe_auc(average_precision_score, yt, yprob)
        roc_auc = _safe_auc(roc_auc_score, yt, yprob)
        brier = float(brier_score_loss(yt, yprob))

        if not np.isnan(pr_auc):
            pr_aucs.append(pr_auc)
        if not np.isnan(roc_auc):
            roc_aucs.append(roc_auc)
        mccs.append(mcc)
        briers.append(brier)

        per_class_rows.append({
            "exploit_pattern": name,
            "support_pos": int(yt.sum()),
            "threshold": round(float(thr[j]), 3),
            "accuracy": round(acc, 4),
            "precision": round(prec, 4),
            "recall": round(rec, 4),
            "f1": round(f1, 4),
            "pr_auc": round(pr_auc, 4) if not np.isnan(pr_auc) else float("nan"),
            "roc_auc": round(roc_auc, 4) if not np.isnan(roc_auc) else float("nan"),
            "mcc": round(mcc, 4),
            "brier": round(brier, 4),
            "tp": int(tp),
            "fp": int(fp),
            "fn": int(fn),
            "tn": int(tn),
        })

    per_class_df = pd.DataFrame(per_class_rows)
    subset_acc = float(np.mean(np.all(y_true == y_pred, axis=1)))
    label_acc = float(np.mean(y_true == y_pred))

    summary = {
        "label_accuracy": round(label_acc, 4),
        "subset_accuracy": round(subset_acc, 4),
        "macro_precision": round(float(per_class_df["precision"].mean()), 4),
        "macro_recall": round(float(per_class_df["recall"].mean()), 4),
        "macro_f1": round(float(per_class_df["f1"].mean()), 4),
        "micro_f1": round(float(f1_score(y_true, y_pred, average="micro", zero_division=0)), 4),
        "macro_pr_auc": round(float(np.mean(pr_aucs)), 4) if pr_aucs else float("nan"),
        "macro_roc_auc": round(float(np.mean(roc_aucs)), 4) if roc_aucs else float("nan"),
        "macro_mcc": round(float(np.mean(mccs)), 4),
        "hamming_loss": round(float(hamming_loss(y_true, y_pred)), 4),
        "mean_brier": round(float(np.mean(briers)), 4),
    }
    return {"summary": summary, "per_class": per_class_df}


def per_class_confusion_table(
    y_true: np.ndarray,
    y_prob: np.ndarray,
    thresholds: Optional[np.ndarray | float] = 0.40,
    class_names: Tuple[str, ...] = EXPLOIT_PATTERNS_10,
) -> pd.DataFrame:
    """Return TP/FP/FN/TN confusion matrix summary per exploit pattern."""
    res = compute_multilabel_metrics(y_true, y_prob, thresholds=thresholds, class_names=class_names)
    df = res["per_class"]
    return df[["exploit_pattern", "support_pos", "tp", "fp", "fn", "tn", "precision", "recall", "f1"]]


def compute_unsupervised_metrics(
    X_embedded: np.ndarray,
    cluster_labels: np.ndarray,
    y_multilabel: Optional[np.ndarray] = None,
) -> Dict[str, object]:
    """Compute internal cluster quality + held-out external alignment (ARI, NMI, purity).

    Noise label (-1 from DBSCAN/HDBSCAN) is reported separately via `noise_fraction`
    while internal geometric indices are computed on clustered points when >= 2
    clusters exist. External alignment compares clusters against each incident's
    primary (rarest-first) ground-truth exploit pattern strictly post-hoc.
    """
    n_total = len(cluster_labels)
    noise_mask = cluster_labels == -1
    noise_frac = float(np.mean(noise_mask))

    valid_mask = ~noise_mask
    valid_labels = cluster_labels[valid_mask]
    unique_clusters = np.unique(valid_labels)
    n_clusters = int(len(unique_clusters))

    sil = float("nan")
    dbi = float("nan")
    chi = float("nan")
    if n_clusters >= 2 and np.sum(valid_mask) > n_clusters:
        X_v = X_embedded[valid_mask]
        sil = float(silhouette_score(X_v, valid_labels))
        dbi = float(davies_bouldin_score(X_v, valid_labels))
        chi = float(calinski_harabasz_score(X_v, valid_labels))

    ari = float("nan")
    nmi = float("nan")
    purity = float("nan")
    if y_multilabel is not None and len(np.unique(cluster_labels)) >= 2:
        # Derive single dominant label per incident (rarest positive pattern for tie-break)
        class_freq = np.maximum(y_multilabel.sum(axis=0), 1)
        dominant_true = np.zeros(len(y_multilabel), dtype=int)
        for i, row in enumerate(y_multilabel):
            pos = np.where(row == 1)[0]
            if len(pos) > 0:
                dominant_true[i] = int(pos[np.argmin(class_freq[pos])])
        ari = float(adjusted_rand_score(dominant_true, cluster_labels))
        nmi = float(normalized_mutual_info_score(dominant_true, cluster_labels))

        # Hungarian-matched cluster purity on non-noise points
        if n_clusters >= 1:
            n_classes = y_multilabel.shape[1]
            ctab = np.zeros((n_clusters, n_classes), dtype=int)
            for ci, cval in enumerate(unique_clusters):
                idx = np.where(cluster_labels == cval)[0]
                ctab[ci] = y_multilabel[idx].sum(axis=0)
            r_ind, c_ind = linear_sum_assignment(-ctab)
            matched = int(ctab[r_ind, c_ind].sum())
            purity = float(matched / max(int(np.sum(valid_mask)), 1))

    return {
        "n_clusters": n_clusters,
        "noise_fraction": round(noise_frac, 4),
        "silhouette": round(sil, 4) if not np.isnan(sil) else float("nan"),
        "davies_bouldin": round(dbi, 4) if not np.isnan(dbi) else float("nan"),
        "calinski_harabasz": round(chi, 2) if not np.isnan(chi) else float("nan"),
        "ari": round(ari, 4) if not np.isnan(ari) else float("nan"),
        "nmi": round(nmi, 4) if not np.isnan(nmi) else float("nan"),
        "hungarian_purity": round(purity, 4) if not np.isnan(purity) else float("nan"),
    }
