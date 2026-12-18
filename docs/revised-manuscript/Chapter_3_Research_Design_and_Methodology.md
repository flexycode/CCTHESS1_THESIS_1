# CHAPTER 3: RESEARCH DESIGN AND METHODOLOGY

In strict compliance with Thesis 2 methodological standards, this chapter documents only the research design, environment, data curation procedures, forensic simulation protocol, feature engineering specification, machine learning architecture, leakage controls, and human evaluation protocol. All empirical performance outcomes, baseline comparisons, and usability scores are reserved for Chapter 4 (Results and Discussion).

---

## 3.1 Research Design

This study adopts the **Design Science Research Methodology (DSRM)** formalized by Hevner et al. (2004), which is suited to computing research that constructs and evaluates a working software artifact to solve an identified domain problem. Under DSRM, the three-way fragmentation of Web3 exploit intelligence identified in Chapters 1 and 2 is framed as a design problem, and the **ALTFLEX** platform—comprising Engine $\alpha$ (ETL pipeline and analytics dashboard), Engine $\beta$ (Foundry forensic replay engine), and the Exploit Pattern Recognizer (hybrid machine learning pipeline)—constitutes the designed artifact.

The research proceeds across five sequential DSRM activities:
1. **Problem Identification and Motivation** (Chapter 1) and **Definition of Objectives** mapped one-to-one with RQ1–RQ5.
2. **Design and Development** of the Hexagonal TypeScript monorepo, scheduled ETL pipeline, Foundry replay engine, and Python machine learning service (Sections 3.3–3.9).
3. **Demonstration** via a split-deployed operational prototype and reproducible execution-trace benchmark suite.
4. **Empirical and Human Evaluation** combining leak-free algorithmic benchmarking with a quantitative descriptive **System Usability Scale (SUS)** survey (Section 3.10).
5. **Communication** of verified design specifications, empirical findings, and limitations in the Thesis 2 manuscript.

---

## 3.2 Research Environment

Development, simulation, and evaluation operate within a split-deployment cloud topology and dedicated Python ML environment summarized in Table 3.1.

**Table 3.1: ALTFLEX Platform Technology Stack and Research Environment**

| Architectural Layer | Technology | Version / Spec | Operational Role |
| :--- | :--- | :--- | :--- |
| **Runtime & Language** | Node.js & TypeScript | 22.12+ / 5.4 (strict) | Full-stack type safety across monorepo packages |
| **Build & Package Mgmt** | Turborepo & pnpm | 2.x / 10.32 | Monorepo task caching and dependency isolation |
| **Web Frontend** | Next.js & React | 15 / 19 (App Router) | Interactive multi-chain analytics dashboard (hosted on Netlify) |
| **API Gateway (BFF)** | Fastify | 5.x | Rate limiting, Zod schema validation, Prometheus metrics export (hosted on Railway) |
| **Domain Validation** | Zod | 3.22 | Runtime invariant checks on `HackIncident`, `Chain`, `AttackVector` |
| **Primary Database** | PostgreSQL | 16 | ACID storage for normalized incidents, raw JSONB provenance, and ML outputs |
| **Cache & Job Queue** | Redis & BullMQ | 7 / 5.x | Scheduled ETL cron workers, exponential-backoff retries, response caching |
| **Forensic Replay** | Foundry (`forge`, `cast`) & `viem` | Latest / 2.8 | State-forked EVM replay and `debug_traceTransaction` extraction across 5 archive RPC chains |
| **ML Runtime & Libraries** | Python, scikit-learn, XGBoost, SciPy | 3.13 / 1.9 / 3.4 / 1.18 | Preprocessing, unsupervised clustering/novelty scoring, and OvR multi-label classification |
| **Automated Testing** | Vitest, Playwright, Python `unittest` | 3.2 / Latest / Built-in | Hexagonal boundary tests, end-to-end UI tests, and ML leakage-audit tests |
| **Observability & CI/CD** | Prometheus, Grafana, GitHub Actions | Latest | Scheduled container builds, `/health` verification, and operational telemetry scraping |

---

## 3.3 Operational Data Engineering and Forensic Replay Procedures

### 3.3.1 Operational Definition of "Real-Time"

To eliminate ambiguity regarding latency claims, ALTFLEX defines **real-time** operationally as **periodically updated, low-latency scheduled ETL ingestion combined with asynchronous on-demand forensic trace replay**:

- **Scheduled ETL Polling Intervals:** Engine $\alpha$ executes recurring BullMQ cron jobs polling the **DefiLlama Hacks API** every **60 minutes** and synchronizing the **DeFiHackLabs GitHub repository** every **6 hours**, with exponential-backoff retries (maximum 5 attempts) for transient HTTP rate limits or RPC timeouts.
- **Asynchronous Trace Replay Budget:** Engine $\beta$ processes forensic simulation jobs asynchronously via Redis/BullMQ queues so dashboard queries remain unblocked, enforcing a **60-second per-transaction RPC execution timeout** when querying external archive nodes.

### 3.3.2 Multi-Source Deduplication and Provenance Protocol

Because the same DeFi breach frequently appears in both DefiLlama and DeFiHackLabs with inconsistent naming, timestamps, or loss estimates, Engine $\alpha$ enforces deterministic entity resolution before persisting records to PostgreSQL:

1. **Primary Composite Matching Key:** Each incoming record is normalized to `(normalized_protocol_name + utc_incident_date + canonical_chain_id)`, where `normalized_protocol_name` strips punctuation, version suffixes, and whitespace, and `utc_incident_date` aligns timestamps to UTC `YYYY-MM-DD`.
2. **Transaction-Hash and Canonical Identifier Reconciliation:** Whenever a primary exploit `tx_hash` (on EVM chains) or canonical external identifier (`defillama_id`, `defihacklabs_path`) is present, Engine $\alpha$ resolves matches across ±1 UTC day boundaries to prevent midnight-UTC split duplicates.
3. **Source Provenance Preservation:** Merged records retain both `defillama_url` and `defihacklabs_path`, store raw unmerged JSON payloads in an audit JSONB column, and enforce domain invariants via Zod (e.g., `fundsReturned <= lossUsd`).

### 3.3.3 Exploit Replay Protocol (Engine $\beta$)

For incidents occurring on the five archive-accessible EVM chains (**Ethereum, BNB Chain, Polygon, Arbitrum, Base**), Engine $\beta$ reconstructs execution traces as follows:

1. **Fork Initialization:** Each Foundry test file from DeFiHackLabs specifies a target `fork_block` height (`exploit_block - 1` or pre-attack state block) and chain identifier, invoked via `forge test --fork-url $ARCHIVE_RPC_URL --fork-block-number $FORK_BLOCK`.
2. **Trace Extraction:** Using `viem` and `debug_traceTransaction` (with `callTracer` and opcode step logging), Engine $\beta$ extracts internal calls, `DELEGATECALL`/`SELFDESTRUCT`/`SSTORE`/`SLOAD`/`CREATE`/`CREATE2` counts, call-stack depth, gas usage, and token/ETH balance deltas.
3. **Replay Scope Limits:** Archive RPC rate limits, deprecated third-party state nodes, or exploits relying on off-chain state or multi-block mempool timing can cause non-deterministic replay failures. Each replayed PoC, its repository path, fork block, archive RPC provider requirement, primary `tx_hash`, and known replay constraints are cataloged in the **Appendix A Reproducible PoC Replay Registry**.

---

## 3.4 Dataset Curation, Labeling, Justification, and Expansion Protocol

### 3.4.1 Sample Unit Definition

To prevent multi-PoC or multi-transaction data leakage, **one sample unit** in ALTFLEX's machine learning corpus is defined strictly as **one unique verified exploit incident** (`incident_id`), mapped to **one primary exploit execution transaction trace** (`tx_hash`). When a DeFiHackLabs PoC contains setup, deployment, or helper calls alongside the core attack call, only the primary exploit execution trace is retained as the sample vector; auxiliary helper transactions are never added as separate rows in the evaluation corpus.

### 3.4.2 Justification of the 120-Incident Baseline and Exact Category Distribution

Following Chu et al. (2023) and Chaliasos et al. (2024)—who demonstrated that artificial vulnerability suites such as SmartBugs poorly reflect real-world DeFi breaches—ALTFLEX anchors its baseline corpus on **120 verified, deterministically replayable real-world DeFiHackLabs exploit incidents** (`EVD-001` through `EVD-120`) executed across the five supported EVM chains. The sample size of 120 reflects the verified intersection of incidents meeting four inclusion criteria: (1) confirmed DeFi protocol breach within 2016–2025, (2) deployment on Ethereum, BNB Chain, Polygon, Arbitrum, or Base, (3) executable Foundry PoC passing deterministic state-forked replay, and (4) complete `debug_traceTransaction` feature extraction.

Because a single real-world exploit often combines multiple mechanisms (for example, a Flash Loan financing Oracle Manipulation or Reentrancy), the 120 baseline incidents carry **195 positive multi-label assignments** across the 10 on-chain Exploit Patterns (mean label cardinality = **1.625** labels per incident). Table 3.2 specifies the exact baseline per-category distribution and inverse-prevalence class weights (`scale_pos_weight = N_neg / N_pos`).

**Table 3.2: Baseline 120-Incident Corpus Per-Pattern Support and Imbalance Weights**

| # | Exploit Pattern Class | Positive Incidents ($N_{\text{pos}}$) | Negative Incidents ($N_{\text{neg}}$) | Prevalence (%) | OvR Weight ($N_{\text{neg}} / N_{\text{pos}}$) |
| :---: | :--- | :---: | :---: | :---: | :---: |
| 1 | Flash Loan | 32 | 88 | 26.67% | 2.75 |
| 2 | Logic Error | 29 | 91 | 24.17% | 3.14 |
| 3 | Oracle Manipulation | 26 | 94 | 21.67% | 3.62 |
| 4 | Access Control | 25 | 95 | 20.83% | 3.80 |
| 5 | Reentrancy | 17 | 103 | 14.17% | 6.06 |
| 6 | Arithmetic Overflow | 15 | 105 | 12.50% | 7.00 |
| 7 | Bridge Exploit | 15 | 105 | 12.50% | 7.00 |
| 8 | Front-Running | 14 | 106 | 11.67% | 7.57 |
| 9 | Self-Destruct | 12 | 108 | 10.00% | 9.00 |
| 10 | Delegatecall Injection | 10 | 110 | 8.33% | 11.00 |

### 3.4.3 Label Verification and Thesis 2 Dataset Expansion Protocol

Addressing Engelen et al.'s (2021) warning against unverified dataset labels, ground-truth multi-label annotations undergo a three-step provenance audit:
1. **Cross-Source Label Alignment:** Initial tags from DefiLlama and DeFiHackLabs post-mortem headers are mapped to ALTFLEX's standardized 10-pattern definitions (Section 1.5.2).
2. **Trace-Evidence Verification:** Two research team members independently verify each assigned label against the replayed Foundry execution trace (e.g., confirming `DELEGATECALL` target mutation for Delegatecall Injection or `SELFDESTRUCT` execution for Self-Destruct), resolving disagreements through documented post-mortem consensus.
3. **Thesis 2 Dataset Expansion & Train-Only Supplementation:** In Thesis 2, the corpus is expanded along two tracks: (a) newly indexed real DeFiHackLabs PoCs verified under the identical replay criteria, and (b) controlled **train-fold-only tabular supplementation** (`MinorityTabularAugmenter`) for scarce classes with fewer than 22 training positives, following Chalé and Bastian (2022) and Zouhri and Idri (2024). Generated synthetic records are audited against real training distributions using two-sample Kolmogorov–Smirnov tests (Wolf et al. 2024) and are **never placed inside validation or test partitions**.

---

## 3.5 Feature Engineering and 28-vs-26 Feature Reconciliation

### 3.5.1 Complete 28-Feature Specification and Ablation Design

To resolve the discrepancy noted during Thesis 1 between 28 extracted variables and 26 features retained for modeling, ALTFLEX formalizes three nested feature sets summarized in Table 3.3:

- **Full Extracted Vector (`full_28`):** Engine $\beta$ extracts **25 pure structural EVM execution-trace features**, **1 non-volatile protocol context flag** (`pre_audit_status`), and **2 volatile metadata fields** (`loss_amount_log`, `chain_id`) for database storage and ablation diagnostics.
- **Non-Volatile Modeling Vector (`non_volatile_26` — Default):** Drops `loss_amount_log` and `chain_id` prior to scaling, clustering, and classification so models cannot memorize dollar-loss magnitude or blockchain identity.
- **Pure Structural Trace Vector (`structural_25` — Ablation):** Drops `pre_audit_status` as well, isolating strictly single-transaction EVM execution mechanics.

**Table 3.3: Complete 28-Variable Feature Schema and Modeling Inclusion Status**

| Feature Group | Exact Feature Identifiers | Count | Retained in `non_volatile_26`? | Retained in `structural_25`? |
| :--- | :--- | :---: | :---: | :---: |
| **Call-Graph & Control-Flow Structural Trace** | `unique_addresses_called`, `total_internal_txns`, `max_call_depth`, `recursive_call_detected`, `recursive_call_depth`, `reverted_calls_count`, `cross_contract_call_ratio` | 7 | Yes | Yes |
| **Opcode & State-Mutation Structural Trace** | `delegatecall_count`, `selfdestruct_count`, `create_create2_count`, `sstore_count`, `sload_count`, `storage_slots_mutated` | 6 | Yes | Yes |
| **Gas & Value-Flow Structural Trace** | `total_gas_used`, `gas_per_internal_txn`, `call_value_total`, `balance_change_magnitude`, `transfer_count`, `approval_count` | 6 | Yes | Yes |
| **DeFi Economic & Privileged Signature Trace** | `flash_loan_sig_count`, `has_large_borrow_repay`, `oracle_read_sig_count`, `has_price_oracle_before_swap`, `swap_sig_count`, `admin_sig_count` | 6 | Yes | Yes |
| **Contextual Protocol Metadata** | `pre_audit_status` (binary: audited pre-exploit = 1, else 0) | 1 | Yes | No (Dropped in 25-feature ablation) |
| **Volatile Metadata (Suppressed)** | `loss_amount_log`, `chain_id` | 2 | **No (Dropped)** | **No (Dropped)** |
| **Total Extracted** | | **28** | **26** | **25** |

### 3.5.2 Corrected Feature Transformation and `RobustScaler` Rationale

Raw EVM trace variables such as `total_gas_used`, `sstore_count`, and `balance_change_magnitude` span several orders of magnitude and exhibit severe right-skewness. Rather than misattributing scaling to neural-network saturation effects in decision trees—which are invariant to monotonic feature rescaling—ALTFLEX applies a two-step transformation (`log1p` on non-negative count/gas features followed by **`RobustScaler`** median/IQR scaling) for three sound reasons:
1. **Distance-Based Unsupervised Stability:** Stage 1 clustering algorithms (K-Means, Hierarchical Ward, DBSCAN, HDBSCAN, GMM) and PCA compute Euclidean or Mahalanobis distances where unscaled gas counts ($10^6$) would completely overwhelm small opcode counts (`delegatecall_count`) and binary flags.
2. **Outlier Resilience:** Subtracting the training median and dividing by the interquartile range ($Q_3 - Q_1$) prevents a handful of extreme gas-loop exploits from compressing typical transaction variance under Min-Max or Z-score scaling.
3. **Cross-Model Consistency:** Ensures identical feature representations across linear baselines (Logistic Regression) and hybrid tree ensembles for transparent feature inspection.

Collinearity diagnostics (`|Pearson r| >= 0.85`) are computed strictly on training splits prior to modeling.

---

## 3.6 Machine Learning Architecture (Hybrid Unsupervised and Supervised Pipeline)

To combine unsupervised structural discovery and zero-day anomaly awareness with accurate multi-label pattern recognition under scarce labeled data, ALTFLEX implements a **Two-Stage Hybrid Unsupervised + Supervised Pipeline** (`ml-engineering/altflex_ml/`).

### 3.6.1 Stage 1: Unsupervised Structural Discovery and Novelty Scoring

Fitted strictly on training partitions (`X_train_scaled`) before inductive projection onto held-out evaluation sets:
1. **Principal Component Analysis (PCA):** Compresses scaled trace features into orthogonal principal components for 2D/3D visualization and noise-reduced clustering.
2. **Gaussian Mixture Model (GMM — Selected Primary Representation Model):** Uses expectation-maximization with covariance type (`diag` or `full`) and component count $k \in \{4, 5, 6, 8, 10\}$ selected via Bayesian Information Criterion (BIC). Unlike hard spherical partitioning, GMM outputs **soft posterior probabilities** $P(c_k \mid x)$ that naturally align with overlapping multi-label DeFi exploit mechanics (e.g., combined Flash Loan + Oracle Manipulation).
3. **HDBSCAN (Selected Density/Outlier Discovery Model):** Discovers non-spherical, variable-density exploit clusters without pre-specifying $k$ and isolates structurally unusual traces as noise (`-1`).
4. **Comparative Clustering Baselines:** **K-Means** (with $k \in [2, 10]$ Silhouette/Elbow sweep), **Hierarchical Agglomerative Clustering (Ward linkage)** (producing an interpretable exploit dendrogram), and **DBSCAN** (with adaptive $k$-distance $\varepsilon$ selection).
5. **Isolation Forest (Zero-Day Novelty Detector):** Computes an unsupervised structural anomaly severity score (`-decision_function`) to flag out-of-distribution or potentially novel exploit combinations without requiring prior labels.
6. **Co-Occurrence Association Rules:** Computes support, confidence, and lift across discretized structural trace flags (`flag:flash_loan_sig`, `flag:recursive_call`, `flag:oracle_before_swap`, `flag:delegatecall`, `flag:selfdestruct`) and exploit patterns on training data for human-auditable rule discovery.

### 3.6.2 Stage 2: Supervised and Hybrid Multi-Label Classification Benchmark

All models implement One-vs-Rest (OvR) multi-label prediction across the 10 Exploit Pattern classes and are benchmarked on identical splits:
1. **Rule-Based Heuristic Baseline:** Transparent domain thresholds on opcode and signature indicators (`flash_loan_sig_count`, `recursive_call_detected`, `delegatecall_count`, `selfdestruct_count`).
2. **OvR Logistic Regression:** Class-balanced discriminative linear baseline (`C=0.5`).
3. **OvR Random Forest:** Class-balanced bagging ensemble (`n_estimators=200`, `max_depth=6`).
4. **OvR HistGradientBoosting:** Regularized histogram gradient-boosted decision trees (`max_iter=150`, `max_depth=3`, `l2_regularization=1.0`, `class_weight="balanced"`).
5. **OvR XGBoost (Supervised Only):** Shallow regularized boosted trees (`n_estimators=300`, `max_depth=3`, `learning_rate=0.05`, `subsample=0.7`, `colsample_bytree=0.7`, `reg_alpha=1.0`, `reg_lambda=1.0`, dynamic `scale_pos_weight = N_neg / N_pos`).
6. **Hybrid Unsupervised + OvR XGBoost (Real-Only & Train-Augmented Variants):** Concatenates the 26/25 scaled non-volatile features with Stage 1 leak-free unsupervised features (`PCA` top components, `GMM` posterior probabilities, and `IsolationForest` anomaly score) inside each training fold, evaluated both on 100% real training data and with train-fold-only `MinorityTabularAugmenter` supplementation.

---

## 3.7 Data Leakage Prevention and Generalization Validation Design

To eliminate optimistic bias and directly test unseen-protocol and temporal generalization, ALTFLEX enforces five programmatic leakage guards verified by automated unit tests (`test_leakage_audit.py`):

1. **Incident- and Protocol-Grouped 5-Fold Stratified Cross-Validation (`IncidentProtocolGroupKFold`):** Groups records by `protocol_group` and asserts zero shared `incident_id` across folds while balancing rare multi-label counts. Multiple PoCs or historical incidents from the same protocol family never span training and evaluation folds.
2. **Temporal Holdout Split (`TemporalHoldoutSplit`):** Sorts incidents chronologically by `incident_date`, training on the earliest 80% and evaluating strictly on the newest 20% to measure resilience against temporal exploit evolution.
3. **Leave-One-Protocol-Group-Out (`LeaveOneProtocolGroupOut`):** Holds out repeated protocol families completely to quantify unseen-protocol generalization.
4. **Strict Fold-Internal Fitting (Zero Transductive Leakage):** Imputation medians, `log1p`, `RobustScaler`, `PCA`, `GMM`, `IsolationForest`, `MinorityTabularAugmenter`, and per-class threshold calibration (via internal 3-fold out-of-fold search within `X_train`) are fitted **exclusively on training folds** and never inspect validation or test records.
5. **100% Real Held-Out Test Sets:** Generated synthetic minority records exist strictly inside training partitions during augmentation ablations; evaluation metrics are computed solely on unmodified real exploit traces.

---

## 3.8 Evaluation Metrics Protocol

To avoid single-threshold bias (e.g., relying solely on Macro F1 at threshold 0.40), Chapter 4 reports a comprehensive multi-metric suite:

- **Threshold-Independent Ranking Metrics:** **Macro & Per-Class Precision-Recall AUC (PR-AUC)** (sensitive to rare positive exploit classes) and **Macro & Per-Class ROC-AUC** (measuring true-positive vs. false-positive trade-offs across all thresholds).
- **Imbalance-Aware & Exact Multi-Label Metrics:** **Matthews Correlation Coefficient (MCC)** (incorporating TP, TN, FP, FN), **Macro Precision**, **Macro Recall**, **Macro F1-Score** (target $\ge 0.80$), **Micro F1-Score**, **Label Accuracy**, **Subset Accuracy** (exact 10-label vector match), **Hamming Loss** (fraction of misclassified label-instance pairs), **Brier Score** (probability calibration), and **Per-Class Confusion Matrices (TP, FP, FN, TN)**.
- **Unsupervised Cluster Quality Metrics:** **Silhouette Score**, **Davies–Bouldin Index**, and **Calinski–Harabasz Index** (internal geometric quality), plus **Adjusted Rand Index (ARI)**, **Normalized Mutual Information (NMI)**, and **Hungarian-Matched Purity** computed strictly post-hoc on held-out test projections.

---

## 3.9 System Prototype Architecture and End-to-End Integrated Workflow

ALTFLEX enforces Cockburn's (2020) Hexagonal Architecture inside a Turborepo monorepo. Core entities (`HackIncident`, `Chain`, `AttackVector`) and Zod invariants reside in `@aegis/core` with zero infrastructure dependencies, communicating exclusively via Ports implemented by PostgreSQL, Redis/BullMQ, DefiLlama, DeFiHackLabs, Foundry, Fastify, and Python ML adapters. Figure 3.1 illustrates the complete end-to-end operational workflow from multi-source ingestion to dashboard visualization.

```mermaid
flowchart LR
    S1["DefiLlama Hacks API\n(60-min BullMQ Cron)"] --> E1["Engine Alpha: ETL Worker\nNormalize + Composite/TxHash\nDeduplication + Zod Validation"]
    S2["DeFiHackLabs GitHub\n(6-hr BullMQ Cron)"] --> E1
    E1 --> DB[("PostgreSQL 16\nHackIncident + Raw Provenance")]
    S2 --> E2["Engine Beta: Foundry Replay\nforge --fork-url Archive RPC\ndebug_traceTransaction (60s cap)"]
    E2 --> FE["28-Var Feature Extractor\nDrop loss_amount_log & chain_id\n-> 26 Non-Volatile / 25 Structural"]
    FE --> ML["Python 3.13 ML Service\nlog1p + RobustScaler\nStage 1: GMM + HDBSCAN + IsoForest\nStage 2: OvR XGBoost Multi-Label"]
    ML --> DB
    DB --> API["Fastify 5 API Gateway\nRate Limit + Zod + /metrics"]
    API --> UI["Next.js 15 Dashboard\nMulti-Chain Filters, Trends,\nTrace & Pattern Explanations"]
    API --> OBS["Prometheus (10s scrape)\n& Grafana Observability"]
```

**Figure 3.1:** End-to-End Integrated Workflow of ALTFLEX Across Data Ingestion, Deduplication, Foundry Forensic Replay, Hybrid ML Inference, API Gateway, and Dashboard Visualization.

Automated software quality verification runs via GitHub Actions (`ci.yml`, `deploy-backend.yml`, `deploy-frontend.yml`), executing `Vitest` unit/hexagonal-boundary suites, `Playwright` browser end-to-end flow checks, and post-deployment `/health` probes.

---

## 3.10 Human Evaluation Protocol and Ethical Considerations

### 3.10.1 Evaluator Qualifications and Sampling

Human evaluation employs purposive sampling across two participant groups:
1. **IT and Cybersecurity Practitioners ($n = 5\text{–}8$):** Individuals holding professional, academic, or research experience in smart contract auditing, DeFi security, software architecture, or data engineering, assessing data accuracy, taxonomy clarity, and analytical utility.
2. **Target End-Users ($n = 5\text{–}8$):** Web3 security researchers, computer science students specializing in machine learning or digital forensics, and DeFi developers assessing dashboard usability and workflow clarity.

### 3.10.2 Guided Walkthrough Tasks and Survey Instrument

Each participant completes a remote, sequential 25–30 minute session (orientation, informed consent, 15–20 minute guided walkthrough, and 10-minute survey) covering five standardized tasks on the deployed Next.js dashboard:
1. Filter historical exploit incidents by blockchain network and standardized 15-category Attack Vector.
2. Search a specific protocol (`HackIncident`) and verify preserved DefiLlama/DeFiHackLabs source provenance links and pre-deployment audit status.
3. Inspect aggregated financial loss and temporal trend visualizations across chains.
4. Trigger or inspect a Foundry execution-trace summary and review multi-label Exploit Pattern probabilities and feature attributions.
5. Interpret an unsupervised cluster assignment and Isolation Forest novelty flag.

Participants then complete the standard **10-item System Usability Scale (SUS)** (Brooke 1996) on a 5-point Likert scale (1 = Strongly Disagree to 5 = Strongly Agree), supplemented by 5 domain-specific Likert items assessing perceived **data accuracy, provenance completeness, and pattern explainability** (full instrument in Appendix B).

### 3.10.3 Scoring Procedure and Interpretation Boundaries

Individual SUS scores are computed using Brooke's (1996) standard formula:

$$\text{SUS} = 2.5 \times \left[ \sum_{i \in \{1,3,5,7,9\}} (x_i - 1) + \sum_{i \in \{2,4,6,8,10\}} (5 - x_i) \right]$$

yielding a 0–100 scale analyzed via descriptive statistics (mean, standard deviation, median, and per-item means) and benchmarked against Bangor et al.'s (2009) adjective-rating thresholds (scores $> 68$ indicating above-average usability). Conclusions from this evaluation are **explicitly restricted to descriptive usability and perceived data-completeness feedback**; no causal claims of real-world attack prevention are inferred from usability ratings.

### 3.10.4 Ethical Considerations and Data Governance

Participation is voluntary and preceded by informed consent detailing study purpose, session duration, and withdrawal rights. No personally identifiable information beyond role group (practitioner vs. end-user) is recorded; anonymized survey spreadsheets are stored in access-controlled team storage and retained solely for Thesis 2 academic verification before scheduled post-completion disposal. Because all exploit records and Foundry PoCs are ingested strictly from public repositories (DefiLlama and DeFiHackLabs), no human-subject risk or private wallet surveillance is involved in the ETL or ML pipelines.
