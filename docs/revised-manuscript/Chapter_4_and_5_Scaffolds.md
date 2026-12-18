# CHAPTERS 4 AND 5: RESULTS, DISCUSSION, CONCLUSIONS, AND RECOMMENDATIONS (THESIS 2 SCAFFOLDS)

---

# CHAPTER 4: RESULTS AND DISCUSSION

This chapter presents: (1) the relocated Thesis 1 baseline measurements (preserved for transparent longitudinal comparison and auditability, explaining why Thesis 1 perfect test metrics motivated the Thesis 2 leak-free redesign), and (2) structured empirical reporting templates for Thesis 2 execution on real DeFiHackLabs traces and practitioner SUS evaluations.

---

## 4.1 Relocated Thesis 1 Pre-Revision Baseline (N = 120 Historical Reference)

*Note: Per Prof. Maurat's and Prof. Ramirez's Thesis 1 defense directives, the empirical measurements originally embedded in Thesis 1 Chapter 3 are relocated here. During Thesis 1, a preliminary 5-fold stratified OvR XGBoost model achieved apparent near-perfect test F1 scores (`1.0000` across thresholds `0.40–0.85` and `0.9520` CV Macro F1 on 26 structural features), which Dr. Salazar and the panel flagged as requiring strict incident/protocol grouping, temporal/unseen-protocol holdouts, multi-algorithm benchmarking, and expanded imbalance-aware metrics.*

**Table 4.1: Thesis 1 Pre-Revision Baseline Comparison (120-Incident Historical Snapshot)**

| Method / Model | Macro Precision | Macro Recall | Macro F1-Score | Thesis 1 Observation |
| :--- | :---: | :---: | :---: | :--- |
| Rule-Based Heuristic Baseline | 0.4329 | 0.7428 | 0.5328 | High false-positive rate on overlapping behaviors |
| Pre-Refactor Model (Volatile Metadata Collapse) | 0.1947 | 0.2700 | 0.1947 | Over-relied on `loss_amount_log`; minority classes collapsed |
| Thesis 1 Refactored OvR XGBoost (28 Features) | 0.9693 | 0.9433 | 0.9498 | Uncalibrated metadata leakage risk retained |
| Thesis 1 Refactored OvR XGBoost (26 Structural) | 0.9693 | 0.9455 | 0.9520 | Stratified CV without protocol grouping or OOF threshold isolation |

*(Thesis 1 per-pattern metrics, threshold sweeps, log-loss curves, and Grafana telemetry snapshots—`99.98%` API uptime, `1,204` indexed incidents, `0.02%` gateway error rate—are archived in Thesis 1 baseline records and superseded by the leak-free Thesis 2 evaluation suite below.)*

---

## 4.2 Thesis 2 Dataset Provenance Audit and Per-Category Distribution

Run `python -m altflex_ml.run_benchmark --data <real_traces.csv> --output-dir ml-engineering/outputs` and populate Table 4.2 from `run_manifest.json`.

**Table 4.2: Thesis 2 Audited Real-World EVM Trace Corpus Summary**

| Audit Metric | Observed Value (`real_traces.csv`) | Verification Status |
| :--- | :---: | :--- |
| Total Verified Exploit Incidents (`incident_id` unique) | *Pending real CSV run* | Duplicate IDs = 0 |
| Unique Primary Transaction Hashes (`tx_hash` unique) | *Pending real CSV run* | Duplicate hashes = 0 |
| Unique Protocol Families (`protocol_group`) | *Pending real CSV run* | Grouped in CV |
| Chains Represented (5 Core EVM Networks) | *Pending real CSV run* | Ethereum, BNB, Polygon, Arbitrum, Base |
| Mean Multi-Label Cardinality | *Pending real CSV run* | Baseline was 1.625 |

---

## 4.3 Stage 1 Unsupervised Structural Discovery and Anomaly Detection Results

Populate Table 4.3 from `ml-engineering/outputs/unsupervised_benchmark.csv` (Temporal Holdout, zero transductive leakage).

**Table 4.3: Unsupervised Clustering & Novelty Benchmark (Held-Out Future Incidents)**

| Algorithm | Clusters Discovered | Test Noise Frac | Test Silhouette | Test Davies–Bouldin | Held-Out ARI | Held-Out NMI | Hungarian Purity |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| K-Means (Silhouette-optimal $k$) | *TBD* | 0.0000 | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* |
| **GMM (BIC-selected — Selected Representation)** | *TBD* | 0.0000 | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* |
| Hierarchical (Ward) | *TBD* | 0.0000 | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* |
| DBSCAN ($k$-distance $\varepsilon$) | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* |
| **HDBSCAN (Selected Density/Outlier Model)** | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* |

*(Include `fig1_unsupervised_clusters_pca.png`, `fig2_dendrogram_and_ksweep.png`, Isolation Forest novelty scores on unseen exploits, and top training-partition co-occurrence association rules from `association_rules.csv`.)*

---

## 4.4 Stage 2 Supervised & Hybrid Multi-Label Benchmarking (Group CV, Temporal, LOPO)

Populate Tables 4.4 and 4.5 from `group_cv_benchmark.csv`, `temporal_holdout_benchmark.csv`, `lopo_benchmark.csv`, and `per_class_metrics_hybrid.csv`.

**Table 4.4: Leak-Free 5-Fold Incident/Protocol Group CV Benchmark (26 Non-Volatile Features)**

| Model | Label Acc | Subset Acc | Macro P | Macro R | Macro F1 | Macro PR-AUC | Macro ROC-AUC | Macro MCC | Hamming Loss |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Rule-Based Heuristic | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* |
| OvR Logistic Regression | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* |
| OvR Random Forest | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* |
| OvR HistGradientBoosting | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* |
| OvR XGBoost (Supervised Only) | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* |
| **Hybrid Unsupervised + XGBoost (Real Only)** | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* |
| **Hybrid Unsupervised + XGBoost (Real + Train Aug)** | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* |

**Table 4.5: Generalization Stress Tests & Feature Ablation (25 Structural vs. 26 Non-Volatile vs. 28 Full)**

| Evaluation Regime / Ablation | Primary Model | Macro F1 | Macro PR-AUC | Macro ROC-AUC | Macro MCC | Key Finding |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| Temporal Holdout (Earliest 80% -> Latest 20%) | Hybrid Unsupervised + XGBoost | *TBD* | *TBD* | *TBD* | *TBD* | *Discuss chronological drift* |
| Leave-One-Protocol-Group-Out (LOPO) | Hybrid Unsupervised + XGBoost | *TBD* | *TBD* | *TBD* | *TBD* | *Discuss unseen-protocol generalization* |
| Ablation: `structural_25` (No `pre_audit_status`) | Hybrid Unsupervised + XGBoost | *TBD* | *TBD* | *TBD* | *TBD* | *Isolate pure EVM trace signal* |
| Ablation: `non_volatile_26` (Default) | Hybrid Unsupervised + XGBoost | *TBD* | *TBD* | *TBD* | *TBD* | *Confirm no metadata reliance* |
| Ablation: `full_28` (With Volatile Metadata) | Hybrid Unsupervised + XGBoost | *TBD* | *TBD* | *TBD* | *TBD* | *Quantify metadata bias delta* |

---

## 4.5 Platform Capability Benchmarking Against Existing Systems

**Table 4.6: Functional Capability Comparison of ALTFLEX vs. Existing Web3 Security Systems**

| Capability Dimension | TxSpector (Zhang et al. 2020) | DeFiRanger (Wu et al. 2021) | Flashot (Cao et al. 2021) | Static REKT Snapshots (Padalkar & Ghura 2023) | ALTFLEX (Thesis 2) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Multi-Chain Historical Repository (10+ Chains) | No (ETH only) | No (ETH only) | No (ETH only) | Static snapshot | **Yes (Scheduled ETL)** |
| Cross-Source Deduplication & Provenance | No | No | No | No | **Yes (Composite + TxHash)** |
| Standardized 15-Vector Taxonomy | Partial | Price manip. | Flash loan only | Partial scam types | **Yes (15 DB / 10 ML)** |
| Deterministic Foundry PoC Trace Replay | Runtime trace | Runtime cash-flow | Manual snapshot | None | **Yes (5 EVM Chains)** |
| Unsupervised + Multi-Label Trace ML | Rule-based | Single-vector ML | None | Metadata only | **Yes (GMM/HDBSCAN/IsoForest + OvR XGBoost)** |
| Interactive Multi-Filter Web Dashboard | No | No | Visual diagram | No | **Yes (Next.js 15)** |

---

## 4.6 Descriptive Human Usability Evaluation (SUS & Data Completeness)

*(Populate following practitioner [$n = 5\text{–}8$] and target end-user [$n = 5\text{–}8$] guided walkthrough sessions using Appendix B's instrument. Restrict interpretation strictly to descriptive usability and perceived data completeness against Bangor et al. 2009 benchmarks.)*

---

# CHAPTER 5: SUMMARY, CONCLUSIONS, AND RECOMMENDATIONS

*(Complete after Chapter 4 empirical execution, mapping each conclusion directly to RQ1–RQ5.)*

- **5.1 Summary of Findings (Mapped to RQ1–RQ5):**
  - RQ1: Standardized 15-vector / 10-pattern domain schema (`HackIncident`, `Chain`, `AttackVector`) in `@aegis/core`.
  - RQ2: Scheduled BullMQ ETL pipeline with composite/tx-hash deduplication and raw provenance preservation.
  - RQ3: Interactive Next.js 15 dashboard supporting multi-chain filtering and trace/pattern reporting.
  - RQ4: Leak-free Hybrid Unsupervised + Supervised ML pipeline (`altflex_ml`) eliminating metadata, transductive, and multi-PoC leakage.
  - RQ5: Empirical multi-metric benchmarking and descriptive SUS evaluation results *(populate from Ch. 4)*.
- **5.2 Conclusions** *(grounded strictly in observed Chapter 4 findings without causal attack-prevention claims)*.
- **5.3 Recommendations** *(future expansion of Foundry archive-node coverage to Layer-2 rollups, continuous inter-annotator label auditing, and longitudinal temporal drift monitoring)*.
