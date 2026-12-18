"""End-to-end CLI benchmark runner for ALTFLEX Thesis 2 ML Engineering."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.cluster.hierarchy import dendrogram, linkage

from .metrics import compute_multilabel_metrics
from .preprocessing import EVMFeaturePreprocessor, MinorityTabularAugmenter, collinearity_report, synthetic_fidelity_report
from .schema import EXPLOIT_PATTERNS_10, NON_VOLATILE_FEATURES_26, audit_exploit_dataset, generate_dry_run_dataset
from .splits import IncidentProtocolGroupKFold, LeaveOneProtocolGroupOut, TemporalHoldoutSplit
from .supervised import HybridUnsupervisedXGBoost, run_supervised_benchmark
from .unsupervised import UnsupervisedExploitSuite, mine_cooccurrence_rules


def _save_figures(
    out_dir: Path,
    unsup_res: Dict[str, object],
    cv_res: Dict[str, object],
    ablation_df: pd.DataFrame,
    y_test_dom: np.ndarray,
) -> None:
    # 1. PCA 2D Unsupervised Clusters (GMM vs HDBSCAN)
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    Z = unsup_res["pca_2d_test"]
    for ax, lbls, title in [
        (axes[0], unsup_res["gmm_test_labels"], "Held-Out Test: GMM Soft Clusters (PCA 2D)"),
        (axes[1], unsup_res["hdbscan_test_labels"], "Held-Out Test: HDBSCAN Density + Outliers (PCA 2D)"),
    ]:
        for c in sorted(set(lbls)):
            pts = Z[lbls == c]
            if c == -1:
                ax.scatter(pts[:, 0], pts[:, 1], c="#d1495b", marker="x", s=45, label="Noise / Novelty")
            else:
                ax.scatter(pts[:, 0], pts[:, 1], s=38, alpha=0.85, label=f"Cluster {c}")
        ax.set_title(title)
        ax.set_xlabel("PC 1")
        ax.set_ylabel("PC 2")
        ax.legend(fontsize=8)
    plt.tight_layout()
    fig.savefig(out_dir / "fig1_unsupervised_clusters_pca.png", dpi=150)
    plt.close(fig)

    # 2. Hierarchical Dendrogram + K-Means Silhouette Sweep
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8))
    Z_link = linkage(unsup_res["agg_linkage_data"][:40], method="ward")
    dendrogram(Z_link, ax=axes[0], no_labels=True, color_threshold=0)
    axes[0].set_title("Hierarchical Ward Dendrogram (Training Partition)")
    axes[0].set_ylabel("Ward Distance")

    ks = unsup_res["k_sweep"]
    axes[1].plot(ks["k"], ks["train_silhouette"], marker="o", color="#1b4965")
    axes[1].set_title("K-Means Train Silhouette Across k")
    axes[1].set_xlabel("Number of Clusters (k)")
    axes[1].set_ylabel("Silhouette Score")
    plt.tight_layout()
    fig.savefig(out_dir / "fig2_dendrogram_and_ksweep.png", dpi=150)
    plt.close(fig)

    # 3. Supervised & Hybrid Model Comparison
    sdf = cv_res["summary_table"]
    fig, ax = plt.subplots(figsize=(11, 5.2))
    x = np.arange(len(sdf))
    w = 0.25
    ax.bar(x - w, sdf["macro_f1"], width=w, label="Macro F1", color="#1b4965")
    ax.bar(x, sdf["macro_pr_auc"], width=w, label="Macro PR-AUC", color="#62b6cb")
    ax.bar(x + w, sdf["macro_roc_auc"], width=w, label="Macro ROC-AUC", color="#ca6702")
    ax.axhline(0.80, linestyle="--", color="#bb3e03", linewidth=1.2, label="Target Threshold (0.80)")
    ax.set_xticks(x)
    ax.set_xticklabels(sdf["model"], rotation=22, ha="right", fontsize=8.5)
    ax.set_ylim(0.0, 1.08)
    ax.set_title("Leak-Free 5-Fold Incident/Protocol Group CV Benchmark")
    ax.legend(fontsize=8.5)
    plt.tight_layout()
    fig.savefig(out_dir / "fig3_model_benchmark.png", dpi=150)
    plt.close(fig)

    # 4. Feature Ablation + Top Feature Importances
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    axes[0].bar(ablation_df["feature_mode"], ablation_df["macro_f1"], color=["#2a9d8f", "#264653", "#e76f51"])
    axes[0].set_ylim(0.0, 1.05)
    axes[0].set_title("Feature Set Ablation (25 Structural vs. 26 Non-Volatile vs. 28 Full)")
    axes[0].set_ylabel("Macro F1 (Group CV)")

    fi = cv_res["feature_importances"].head(12).iloc[::-1]
    axes[1].barh(fi["feature"], fi["mean_gain_importance"], color="#1b4965")
    axes[1].set_title("Top 12 Mean Gain Importances (Hybrid Unsupervised + XGBoost)")
    axes[1].set_xlabel("Mean Gain")
    plt.tight_layout()
    fig.savefig(out_dir / "fig4_ablation_and_importance.png", dpi=150)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description="ALTFLEX Thesis 2 Hybrid ML Benchmark Runner")
    parser.add_argument("--data", type=str, default=None, help="Path to real extracted DeFiHackLabs CSV dataset")
    parser.add_argument("--mode", choices=["dry-run", "real"], default="dry-run")
    parser.add_argument("--output-dir", type=str, default="ml-engineering/outputs")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    if args.data is not None:
        df = pd.read_csv(args.data)
        mode_banner = f"REAL DATASET MODE: {args.data}"
    else:
        if args.mode == "real":
            raise ValueError("--data <csv_path> is required when --mode real is selected.")
        df = generate_dry_run_dataset(n_samples=120, seed=args.seed)
        mode_banner = "[DRY-RUN PIPELINE VERIFICATION — SYNTHETIC DATA — NOT EMPIRICAL THESIS RESULTS]"

    print("=" * 84)
    print(mode_banner)
    print("=" * 84)

    audit = audit_exploit_dataset(df)
    print("Dataset Audit:", json.dumps(audit.to_dict(), indent=2))

    Y_all = df[list(EXPLOIT_PATTERNS_10)].to_numpy(dtype=int)

    # 1. Leak-free Temporal Holdout for Unsupervised Discovery Suite
    tr_temp, te_temp = TemporalHoldoutSplit(test_fraction=0.20).split(df)
    prep = EVMFeaturePreprocessor(feature_mode="non_volatile_26")
    X_tr_u = prep.fit_transform(df.iloc[tr_temp])
    X_te_u = prep.transform(df.iloc[te_temp])

    unsup_suite = UnsupervisedExploitSuite(random_state=args.seed)
    unsup_res = unsup_suite.fit_evaluate(X_tr_u, X_te_u, Y_all[tr_temp], Y_all[te_temp])
    print("\n--- Unsupervised Discovery Benchmark (Temporal Holdout, Zero Transductive Leakage) ---")
    print(unsup_res["benchmark_table"].to_string(index=False))

    rules_df = mine_cooccurrence_rules(df.iloc[tr_temp])
    print(f"\n--- Top Co-Occurrence Association Rules (Train Only, count={len(rules_df)}) ---")
    if len(rules_df):
        print(rules_df.head(8).to_string(index=False))

    # 2. 5-Fold Incident/Protocol Group CV
    gkf = IncidentProtocolGroupKFold(n_splits=5, random_state=args.seed)
    cv_splits = list(gkf.split(df, Y_all))
    cv_res = run_supervised_benchmark(df, cv_splits, feature_mode="non_volatile_26", random_state=args.seed)
    print("\n--- 5-Fold Incident/Protocol Group CV Benchmark (26 Non-Volatile Features) ---")
    print(cv_res["summary_table"].to_string(index=False))

    # 3. Temporal Holdout Supervised Check
    temp_res = run_supervised_benchmark(df, [(tr_temp, te_temp)], feature_mode="non_volatile_26", random_state=args.seed)
    print("\n--- Temporal Holdout Supervised Benchmark (Earliest 80% -> Latest 20%) ---")
    print(temp_res["summary_table"].to_string(index=False))

    # 4. Leave-One-Protocol-Group-Out (LOPO) Check
    lopo_splits = [(tr, te) for _, tr, te in LeaveOneProtocolGroupOut(min_test_rows=2, max_folds=5).split(df)]
    lopo_summary = pd.DataFrame()
    if lopo_splits:
        lopo_res = run_supervised_benchmark(df, lopo_splits, feature_mode="non_volatile_26", random_state=args.seed)
        lopo_summary = lopo_res["summary_table"]
        print("\n--- Leave-One-Protocol-Group-Out (LOPO) Generalization Benchmark ---")
        print(lopo_summary.to_string(index=False))

    # 5. Feature Mode Ablation (25 Structural vs. 26 Non-Volatile vs. 28 Full)
    ablation_rows = []
    for fmode in ("structural_25", "non_volatile_26", "full_28"):
        oof_p = np.zeros_like(Y_all, dtype=float)
        for fold_i, (tr_idx, te_idx) in enumerate(cv_splits):
            m = HybridUnsupervisedXGBoost(
                feature_mode=fmode,  # type: ignore[arg-type]
                use_unsupervised_features=True,
                use_train_augmentation=True,
                min_class_support=22,
                tune_thresholds=False,
                random_state=args.seed + fold_i,
            ).fit(df.iloc[tr_idx].reset_index(drop=True), Y_all[tr_idx])
            oof_p[te_idx] = m.predict_proba(df.iloc[te_idx].reset_index(drop=True))
        ab_m = compute_multilabel_metrics(Y_all, oof_p, thresholds=0.40)["summary"]
        ablation_rows.append({
            "feature_mode": fmode,
            "macro_f1": ab_m["macro_f1"],
            "macro_pr_auc": ab_m["macro_pr_auc"],
            "macro_mcc": ab_m["macro_mcc"],
        })
    ablation_df = pd.DataFrame(ablation_rows)
    print("\n--- Feature Ablation (25 vs. 26 vs. 28) ---")
    print(ablation_df.to_string(index=False))

    # 6. Collinearity & Synthetic Fidelity Diagnostics (Train Partition Only)
    col_df = collinearity_report(df.iloc[tr_temp], feature_mode="non_volatile_26")
    aug = MinorityTabularAugmenter(min_class_support=22, random_state=args.seed)
    df_aug, _, syn_mask = aug.augment(df.iloc[tr_temp], Y_all[tr_temp], feature_cols=list(NON_VOLATILE_FEATURES_26))
    fid_df = synthetic_fidelity_report(df_aug[~syn_mask], df_aug[syn_mask], feature_cols=list(NON_VOLATILE_FEATURES_26))

    # Save reports and plots
    unsup_res["benchmark_table"].to_csv(out_dir / "unsupervised_benchmark.csv", index=False)
    cv_res["summary_table"].to_csv(out_dir / "group_cv_benchmark.csv", index=False)
    temp_res["summary_table"].to_csv(out_dir / "temporal_holdout_benchmark.csv", index=False)
    if len(lopo_summary):
        lopo_summary.to_csv(out_dir / "lopo_benchmark.csv", index=False)
    ablation_df.to_csv(out_dir / "feature_ablation.csv", index=False)
    cv_res["feature_importances"].to_csv(out_dir / "hybrid_feature_importances.csv", index=False)
    col_df.to_csv(out_dir / "collinearity_report.csv", index=False)
    fid_df.to_csv(out_dir / "synthetic_fidelity_ks.csv", index=False)
    rules_df.to_csv(out_dir / "association_rules.csv", index=False)
    cv_res["per_class_map"]["Hybrid Unsupervised + XGBoost (Real+Aug)"].to_csv(
        out_dir / "per_class_metrics_hybrid.csv", index=False
    )

    with open(out_dir / "run_manifest.json", "w", encoding="utf-8") as f:
        json.dump(
            {
                "mode_banner": mode_banner,
                "is_synthetic_dry_run": audit.is_synthetic_dry_run,
                "audit": audit.to_dict(),
                "pca_explained_variance_ratio": unsup_res["pca_explained_variance_ratio"],
            },
            f,
            indent=2,
        )

    _save_figures(out_dir, unsup_res, cv_res, ablation_df, Y_all[te_temp].argmax(axis=1))
    print(f"\nOutputs and figures saved to: {out_dir.resolve()}")


if __name__ == "__main__":
    main()
