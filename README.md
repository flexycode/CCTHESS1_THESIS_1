# ALTFLEX: A Real-Time Multi-Chain Web3 Exploit Intelligence Platform

**National University – Manila | College of Computing and Information Technologies (CCIT)**  
**Course:** BSCS-ML / BSCS-DF — Computer Science Thesis 2 (`COM232`, AY 2026–2027)  
**Thesis Adviser:** Dr. Armida P. Salazar  
**Oral Defense Panel:** Prof. Elizeo Q. Ramirez (Chair), Prof. Elsie V. Isip, Prof. John Ivan C. Maurat  

---

## Overview

**ALTFLEX** is an open, reproducible Web3 exploit intelligence platform that unifies historical Decentralized Finance (DeFi) incident metadata with deterministic Ethereum Virtual Machine (EVM) execution-trace replay and interpretable machine learning pattern analysis.

> **Operational Scope Clarification:** In ALTFLEX, "real-time" is defined operationally as **periodically updated scheduled ETL ingestion** (hourly DefiLlama Hacks API polling and 6-hour DeFiHackLabs synchronization via BullMQ) paired with **asynchronous on-demand trace replay** (60-second RPC timeout). ALTFLEX is strictly a **post-incident intelligence and forensic analysis platform**—it does not intercept mempool transactions, audit pre-deployment source code, or prevent zero-day attacks at runtime.

### Architectural Boundaries (Engine α vs. Engine β)

| Subsystem | Supported Networks | Category / Dataset Scope | Core Capabilities |
| :--- | :--- | :--- | :--- |
| **Engine α (ETL Pipeline & Analytics Dashboard)** | **10+ chains** (Ethereum, BNB Chain, Polygon, Arbitrum, Solana, Avalanche, Fantom, Base, Optimism, Gnosis, and additional indexed networks) | **All 15 standardized Attack Vector categories** (2016–2025) | Scheduled BullMQ ingestion, Zod schema validation (`HackIncident`, `Chain`, `AttackVector`), composite-key + `tx_hash` deduplication, PostgreSQL 16 storage, Next.js 15 dashboard |
| **Engine β (Forensic Simulation Engine)** | **5 archive-accessible EVM chains** (Ethereum, BNB Chain, Polygon, Arbitrum, Base) | Reproducible Foundry PoCs from SunWeb3Sec/DeFiHackLabs | State-forked EVM replay (`forge` / `cast` at `exploit_block - 1`) via `debug_traceTransaction` |
| **Exploit Pattern Recognizer (ML Module)** | **5 EVM chains** (same as Engine β) | **10 on-chain Exploit Patterns** (excludes Phishing, Rug Pull, DAO Governance, Replay Attack, DoS) | Leak-free preprocessing (`28 -> 26` non-volatile / `25` structural features), Stage 1 unsupervised discovery & novelty scoring, Stage 2 OvR multi-label classification |

---

## Thesis 2 Major Revision Compliance

Following the October 5, 2026 Thesis 1 defense (**Passed with Major Revisions**), the complete Chapter 1–3 operational revision and Chapter 4–5 scaffolds live in [`docs/revised-manuscript/`](docs/revised-manuscript/):

- **Front Matter & Master Compliance Matrix:** [`00_Front_Matter_and_Compliance_Matrix.md`](docs/revised-manuscript/00_Front_Matter_and_Compliance_Matrix.md) — traces every recommendation from Prof. Isip (16 items), Prof. Maurat (11 items + 5 probing questions), Prof. Ramirez (12 items), and Dr. Salazar.
- **Chapter 1 (Introduction):** [`Chapter_1_Introduction.md`](docs/revised-manuscript/Chapter_1_Introduction.md) — non-repetitive Background, 5 explicit Research Questions (`RQ1`–`RQ5`) mapped 1-to-1 with single-activity SMART Objectives, $\ge 0.80$ Macro F1 justification, 10+ vs. 5 chain boundary table, 15-vs-10 taxonomy mapping, and strictly alphabetical operational definitions.
- **Chapter 2 (Review of Related Literature):** [`Chapter_2_Review_of_Related_Literature.md`](docs/revised-manuscript/Chapter_2_Review_of_Related_Literature.md) — thematic synthesis, Comparative Gap Matrix, explicit three-way structural fragmentation gap, Two-Dimensional Benchmarking Framework, and Dr. Salazar's scarce-data RRL (*Chalé & Bastian 2022*; *Zouhri & Idri 2024*; *Wolf et al. 2024*; *Engelen et al. 2021*) adapted strictly to EVM execution traces (excluding unrelated IPFS/CIC-IDS framing).
- **Chapter 3 (Methodology Only):** [`Chapter_3_Research_Design_and_Methodology.md`](docs/revised-manuscript/Chapter_3_Research_Design_and_Methodology.md) — methodology-only specification (all Thesis 1 empirical results relocated to Chapter 4), deduplication & PoC replay protocols, `N=120` baseline distribution & verification audit, `28 vs. 26 vs. 25` feature reconciliation (with corrected `log1p + RobustScaler` rationale), data leakage guards, end-to-end Mermaid workflow, and descriptive SUS evaluation protocol.
- **Chapters 4 & 5 Scaffolds:** [`Chapter_4_and_5_Scaffolds.md`](docs/revised-manuscript/Chapter_4_and_5_Scaffolds.md)
- **Verified ACM Author/Date References:** [`References_ACM_Author_Date.md`](docs/revised-manuscript/References_ACM_Author_Date.md)
- **Appendices (PoC Registry, SUS Instrument, Defense Q&A):** [`Appendix_PoC_Replay_and_SUS_Instrument.md`](docs/revised-manuscript/Appendix_PoC_Replay_and_SUS_Instrument.md)

---

## ML Engineering Pipeline (`ml-engineering/altflex_ml/`)

To address scarce labeled traces ($N = 120$ baseline across 10 overlapping classes), unseen-protocol risk, and overfitting concerns, Thesis 2 implements a **Two-Stage Hybrid Unsupervised + Supervised Multi-Label Pipeline**:

1. **Stage 1 — Unsupervised Structural Discovery & Novelty Scoring** (fitted strictly inside training folds):
   - **Gaussian Mixture Model (GMM, BIC-selected)** — primary unsupervised representation model producing soft posterior probabilities for overlapping multi-label exploit behaviors.
   - **HDBSCAN** — primary density/outlier discovery algorithm isolating variable-density clusters and rare structural anomalies (`-1`).
   - **Isolation Forest** — continuous unsupervised novelty/anomaly score for structurally out-of-distribution exploits.
   - **K-Means, Hierarchical (Ward), DBSCAN, PCA, and Co-Occurrence Association Rule Mining** — full comparative clustering & interpretability suite adapted from [`ml-engineering/Demo/`](ml-engineering/Demo/).
2. **Stage 2 — Supervised & Hybrid Multi-Label Benchmarking**:
   - Benchmarks **Rule-Based Heuristic**, **OvR Logistic Regression**, **OvR Random Forest**, **OvR HistGradientBoosting**, **OvR XGBoost (Supervised)**, and **Hybrid Unsupervised + OvR XGBoost** (evaluated on 100% real training data and with train-fold-only `MinorityTabularAugmenter`).
3. **Strict Leakage Prevention & Generalization Validation**:
   - `IncidentProtocolGroupKFold` (5-fold multi-label stratified group CV with zero `incident_id` or `protocol_group` overlap)
   - `TemporalHoldoutSplit` (earliest 80% -> newest 20% chronological evaluation)
   - `LeaveOneProtocolGroupOut` (unseen-protocol stress test)
   - Volatile metadata (`loss_amount_log`, `chain_id`) suppressed (`28 -> 26` non-volatile / `25` structural)
   - Automated verification via [`test_leakage_audit.py`](ml-engineering/altflex_ml/tests/test_leakage_audit.py).

### Running the ML Pipeline

```powershell
# 1. Set module path (from repository root)
$env:PYTHONPATH = "$PWD\ml-engineering"

# 2. Run automated data-leakage and isolation unit tests
python -m unittest discover -s ml-engineering/altflex_ml/tests -v

# 3. Run pipeline dry-run verification (explicitly flagged synthetic dry-run corpus)
python -m altflex_ml.run_benchmark --mode dry-run --output-dir ml-engineering/outputs

# 4. Run on live extracted DeFiHackLabs trace dataset (for Thesis 2 Chapter 4 empirical results)
python -m altflex_ml.run_benchmark --data path/to/defihacklabs_traces.csv --output-dir ml-engineering/outputs
```

Interactive pedagogical walkthrough notebook: [`ml-engineering/ALTFLEX_Thesis2_ML_Pipeline.ipynb`](ml-engineering/ALTFLEX_Thesis2_ML_Pipeline.ipynb).

---

## Repository Structure & Privacy Controls

```text
CCTHESS1_THESIS_1/
├── .gitignore                          # Excludes signed rubrics, adviser docx, raw PDFs, tracker xlsx, secrets, outputs
├── README.md                           # Project & Thesis 2 revision documentation
├── docs/
│   ├── revised-manuscript/             # Clean Thesis 2 Chapters 1–3, Ch. 4–5 scaffolds, ACM refs, Appendices, DOCX exporter
│   └── revision-blueprint/             # Strategic restart blueprint & scaffolding references
├── ml-engineering/
│   ├── altflex_ml/                     # Production leak-free hybrid unsupervised + supervised ML package & tests
│   ├── ALTFLEX_Thesis2_ML_Pipeline.ipynb
│   ├── Demo/                           # Course ML reference notebooks (Demo 1–5)
│   └── outputs/                        # Generated plots & CSV benchmark artifacts (gitignored except .gitkeep)
└── Legacy-Code/                        # Archived Thesis 1 repository README
```

*Note: Sensitive local files containing signatures, personal evaluations, or internal course trackers (`docs/panelist-remarks/`, `docs/adviser-remarks/`, `docs/manuscript/*.pdf`, `confluence-agile/*.xlsx`, `.env*`, and raw data CSVs) are excluded from Git tracking via [`.gitignore`](.gitignore).*

---

## Research Team

| Member | Program | Role |
| :--- | :--- | :--- |
| **Buno, Anthonee Kriel S.** | BSCS – DF | Blockchain Engineer / Analytics Engineer |
| **Dalida, Nicko Nehcterg M.** | BSCS – DF | Documentation / Blockchain Developer |
| **Dela Rama, Rinoah Venedict B.** | BSCS – DF | Blockchain Developer |
| **Glodo, Jannah Cleine T.** | BSCS – ML | Documentation / Machine Learning Engineer |
| **Talosig, Jay Arre P.** | BSCS – ML | Project Manager / Machine Learning Engineer |

---

## License & Contact

Developed by the **Artificial Ledger** research team at National University – Manila (CCIT) for academic research and educational use.  
Contact: `flexyledger@gmail.com` / `flexycode.dev@gmail.com`
