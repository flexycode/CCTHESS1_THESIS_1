# CHAPTER 2: REVIEW OF RELATED LITERATURE AND STUDIES

This chapter synthesizes empirical, methodological, and architectural literature informing the design of ALTFLEX across five integrated themes: (1) DeFi exploit evolution and post-audit risk gaps, (2) fragmentation of security intelligence repositories, (3) vulnerability taxonomies, static scanners, and runtime transaction analyzers, (4) machine learning for exploit analysis, scarce labeled attack data, and pipeline auditing, and (5) ETL reliability, multi-chain standardization, visual analytics, and software architecture. Rather than listing isolated paper summaries, each subsection compares findings across studies, identifies recurring methodological weaknesses, and maps those gaps directly to ALTFLEX's architecture.

---

## 2.1 Thematic Review of Related Literature and Studies

### 2.1.1 DeFi Exploit Evolution, Financial Impact, and Post-Audit Gaps

Empirical studies demonstrate that decentralized finance attacks have shifted from isolated syntactic errors toward multi-contract, economically motivated exploits. Atzei et al. (2017) established one of the earliest Ethereum smart contract attack taxonomies—cataloging reentrancy, integer overflow, transaction-ordering dependence, and timestamp manipulation—following the 2016 DAO breach. Expanding into modern DeFi, Werner et al. (2022) and Capponi et al. (2023) mapped how lending pools, automated market makers (AMMs), and cross-chain bridges introduce protocol, oracle, and systemic composability risks that outpace conventional security tooling.

Large-scale incident studies confirm this shift quantitatively. Oosthoek (2021) examined 26 early verified DeFi exploits and found that permissionless cross-protocol composability and flash-loan capital leverage enabled business-logic attacks without traditional coding bugs. Zhou et al. (2023) analyzed 181 DeFi incidents between April 2018 and April 2022 totaling at least $3.24 billion in losses, showing that price-oracle manipulation (15%) and permissionless interaction flaws (10.5%) accounted for substantial damage and that attacks frequently shared structural characteristics amenable to pattern analysis. Focusing on cross-chain infrastructure—which Chainalysis (2023) identified as accounting for 64% of 2022 stolen funds—Azad et al. (2025) modeled 13 bridges across 43 exploits and cataloged 23 bridge-specific attack vectors rooted in off-chain trust failures and on-chain validation omissions. Similarly, Sun et al. (2024) constructed a 34-root-cause taxonomy for DeFi rug pulls, while Alhaidari et al. (2025a) built the Solana-only SolRPDS dataset spanning 3.69 billion transactions and 22,195 rug-pull instances.

Crucially, Beyer (2026) compared 23,818 public audit findings from 22 security firms against 218 real-world exploits ($7.76 billion in losses) from January 2022 to March 2026, revealing a persistent mismatch between vulnerabilities flagged during pre-deployment audits and the attack vectors driving real-world losses. Pérez and Livshits (2021) likewise demonstrated that most contracts flagged by static scanners were never exploited on-chain, whereas many breached contracts passed automated scans unscathed. Collectively, these studies establish that post-incident empirical intelligence—linking attack vectors, financial loss, and pre-deployment audit status—is indispensable alongside pre-deployment code review.

### 2.1.2 Fragmentation of Security Intelligence and Static vs. Live Repositories

Across empirical DeFi research, a second recurring limitation is the absence of a continuously updated, standardized, and programmatically queryable multi-chain incident repository. Li et al. (2020) surveyed blockchain security across data, network, consensus, smart contract, and application layers using manually gathered literature and news reports, leaving no searchable incident dataset. Padalkar and Ghura (2023) trained Logistic Regression and Random Forest classifiers on a single web-scraped snapshot of the DEFIYIELD REKT database, finding that loss amounts, recovered funds, and network identifiers correlated with scam types, yet their static snapshot could not incorporate new exploits or execution traces.

Even major empirical benchmarks suffer from static snapshotting or manual curation overhead. Oosthoek (2021) compiled only 26 incidents via manual search-engine queries; Qian et al. (2023) released a valuable static benchmark of 57 attacks across 99 DeFi protocols (7,340 contracts); and Chaliasos et al. (2024) had to manually curate 127 high-impact incidents ($2.3 billion in losses) alongside 49 auditor surveys because no unified live database existed. Likewise, Cao et al. (2021) introduced Flashot to reconstruct individual flash-loan asset-flow snapshots visually, yet Flashot lacks automated multi-chain ETL ingestion, persistent indexing, and automated classification. Across these works, static one-time academic datasets immediately grow stale as new exploits emerge across Layer-1 and Layer-2 blockchains.

### 2.1.3 Vulnerability Taxonomies, Static Scanners, and Runtime Transaction Analyzers

Systematic reviews highlight severe coverage limitations in static vulnerability scanners and single-chain runtime monitors. Tolmach et al. (2021) observed that formal verification and specification research is constrained by the shortage of labeled real-world vulnerability corpora. Iuliano and Di Nucci (2024) screened 3,380 papers (analyzing 222 primary studies), cataloged 192 smart contract vulnerabilities, 219 detection tools, and 133 benchmarks, and concluded that inconsistent naming conventions and reliance on artificial benchmarks undermine cross-tool comparability. Haouari et al. (2024) similarly found that widely adopted smart contract scanners yield inconsistent or overly conservative outputs across deployed contracts, while Ivanov et al. (2023) noted that over 133 mitigation approaches target syntax-level bugs rather than cross-contract economic logic flaws.

Empirical evaluations corroborate these survey findings. Chaliasos et al. (2024) tested five automated tools against 127 real DeFi exploits and found they could have prevented only 8% of breaches ($149 million, exclusively reentrancy), missing logic and economic exploits. Static inter-contract taint analysis such as FlashDeFier (Wu 2024) improved pre-deployment price-manipulation detection to 76.4%, yet still left 23.6% of real-world cases undetected and provides no post-incident catalog.

Conversely, transaction-level dynamic analyzers demonstrate the diagnostic power of Ethereum Virtual Machine (EVM) execution traces. TxSpector (Zhang et al. 2020) converts raw Ethereum execution traces into Datalog rules to identify reentrancy and integer overflow without source code; DeFiRanger (Wu et al. 2021) lifts raw EVM cash-flow trees to detect direct and indirect price manipulation across 350 million transactions; DeFiTail (Li et al. 2025) combines cross-contract data flows and deep learning to detect flash-loan and access-control attacks; and FlashGuard (Alhaidari et al. 2025b) inspects Ethereum mempool function signatures for non-price flash loans. However, all four runtime systems are confined to Ethereum (or single-chain mempools) and operate as transient detectors rather than persistent, multi-chain forensic repositories with standardized metadata and interpretable ML explanations.

### 2.1.4 Machine Learning for Exploit Analysis, Scarce Labeled Attack Data, and Pipeline Auditing

Applying machine learning to EVM exploit traces introduces three coupled challenges documented across smart contract and cybersecurity literature: scarce labeled minority classes, dataset/label leakage, and model interpretability.

First, De Baets et al. (2024) reviewed 88 machine learning studies for smart contract vulnerability detection and found that tree-based ensembles—including Random Forest and XGBoost (Chen and Guestrin 2016; Breiman 2001)—frequently outperformed classical static analyzers on tabular representations, yet many prior models suffered from circular bias because they trained on noisy labels generated by static scanners rather than verified exploits. Chu et al. (2023) likewise surveyed 88 studies and found pervasive reliance on artificial vulnerability benchmarks such as SmartBugs instead of verified real-world exploits, limiting real-world transferability. While deep learning architectures offer strong representation capacity, Ferrag et al. (2020) demonstrated in comparative cybersecurity benchmarks that deep networks demand substantially larger training corpora and lack native split-level interpretability—an important requirement when security analysts audit why an exploit transaction was flagged. Gradient-boosted decision tree frameworks such as XGBoost (Chen and Guestrin 2016) and histogram-based LightGBM/HistGradientBoosting (Ke et al. 2017; Friedman 2001) provide strong tabular accuracy, native regularization, and inspectable feature importances suited to moderate-sized security corpora.

Second, real-world DeFi PoC corpora such as DeFiHackLabs yield relatively small, imbalanced datasets (e.g., 120 verified baseline EVM exploit incidents across 10 overlapping on-chain classes, where rare patterns such as Delegatecall Injection or Self-Destruct appear in only 10–12 incidents). Recent cybersecurity machine learning literature provides rigorous methodological guidance for learning under scarce labeled attack classes without introducing bias:

- **Synthetic Supplementation vs. Exclusively Synthetic Training:** Chalé and Bastian (2022) demonstrated in controlled cybersecurity classification experiments that supplementing scarce real attack training records with synthetic tabular samples preserved detection performance, whereas models trained exclusively on synthetic data consistently underperformed real-data baselines. Adapted to Web3 EVM traces, this establishes that synthetic trace feature vectors may augment scarce minority exploit classes inside training partitions only, never replacing verified DeFiHackLabs execution traces.
- **Multiclass Mixture Evaluation:** Extending scarce-data augmentation to multiclass attack classification, Zouhri and Idri (2024) evaluated multiple tabular classifiers (including Random Forest, XGBoost, and LightGBM) across varying mixtures of real and conditionally generated tabular records, establishing a systematic experimental protocol for testing whether synthetic supplementation improves minority-class recognition without degrading overall precision.
- **Strict Real-Data Validation Against Held-Out Observations:** Wolf et al. (2024) reviewed synthetic cybersecurity data benchmarking and warned that generated tabular samples must be rigorously audited for distributional fidelity and evaluated strictly against unaugmented, held-out real observations to ensure classifiers learn genuine attack mechanics rather than memorizing synthetic artifacts.
- **Pipeline and Label-Provenance Auditing:** Complementing synthetic benchmarking, Engelen et al. (2021) uncovered systematic flow-construction errors, duplicate artifacts, and mislabeling flaws in widely used security datasets, proving that auditing feature-extraction pipelines and verifying ground-truth label provenance is essential before training or reporting performance.

Third, when labeled data are scarce and novel zero-day exploit combinations continually emerge, **unsupervised learning** provides complementary structural discovery and out-of-distribution detection without relying on noisy labels during representation learning. Gaussian Mixture Models (GMMs) assign soft posterior cluster probabilities that naturally represent multi-label overlapping exploit behaviors (Bishop 2006), whereas density-based HDBSCAN (Campello et al. 2013) discovers variable-density exploit clusters and isolates rare structural anomalies as noise. Combined with Isolation Forest (Liu et al. 2008) for unsupervised anomaly scoring and Association Rule mining for interpretable co-occurrence diagnostics, unsupervised representations fitted strictly on training partitions enrich supervised ensembles while enabling novelty detection on unseen future exploits.

Together, Chalé and Bastian (2022), Zouhri and Idri (2024), Wolf et al. (2024), and Engelen et al. (2021) establish three non-negotiable methodological rules for ALTFLEX: (1) synthetic tabular augmentation must supplement—never replace—real EVM execution traces and must occur strictly inside training folds; (2) all evaluations—including unsupervised projection, threshold tuning, and final scoring—must be measured on 100% real, unaugmented held-out incidents using imbalance-aware metrics (Macro F1, per-class recall, PR-AUC, ROC-AUC, MCC); and (3) the ETL deduplication and PoC labeling pipeline must be explicitly audited to eliminate incident/protocol leakage.

### 2.1.5 ETL Reliability, Multi-Chain Standardization, Visual Analytics, and Software Architecture

Building a maintainable intelligence platform requires synthesizing distributed data engineering, security visualization, and modular software design. General-purpose streaming ETL systems such as Mehmood and Anees' (2022) stream-disk join engine, Karrothu's (2024) high-throughput telemetry ingestion pipeline, and Sserunjogi et al.'s (2025) AirQo environmental ETL pipeline achieve low-latency ingestion for uniform log or sensor streams, yet lack cross-source entity resolution for conflicting third-party exploit reports. Following Kleppmann's (2017) principles of idempotence and write-ahead reliability alongside Sadalage and Fowler's (2012) polyglot persistence model, ALTFLEX combines PostgreSQL 16 for ACID-compliant relational `HackIncident` storage with Redis 7 and BullMQ for transient job queuing and exponential-backoff retries.

In blockchain indexing and visualization, cross-chain query prototypes (Härer 2022), interoperability surveys (Huang et al. 2021; Cheng et al. 2024; Wilson et al. 2026), and Bitcoin-only analytics engines such as BlockSci (Kalodner et al. 2017) focus on raw ledger queries or consensus messaging rather than unified post-incident security metadata. Security dashboards such as Da Cruz and Srivastava (2026) and Madhan et al. (2025) rely on generic IT severity tiers or single threat feeds (AlienVault OTX), while Devendra et al. (2025) observed in a systematic visualization review that academic security dashboards rarely integrate live ETL pipelines with multi-source filtering. Structurally, ALTFLEX enforces Cockburn's (2020) Hexagonal Architecture (Ports and Adapters), Evans' (2003) Domain-Driven Design, Martin's (2017) Dependency Rule, and Richardson's (2019) API Gateway and Database-per-Service patterns (within service boundaries validated by Dragoni et al. 2017 and Garlan and Shaw 1994) so ETL adapters, Foundry replay workers, and the Python ML inference service remain cleanly decoupled.

---

## 2.2 Synthesis and Research Gap Analysis

### 2.2.1 Comparative Platform and Literature Gap Matrix

Table 2.1 synthesizes how representative studies and existing Web3 security systems compare across chain scope, data currency, forensic replay capability, and machine learning methodology.

**Table 2.1: Comparative Platform and Literature Gap Matrix**

| Study / Platform | Network Scope | Data Currency & Source | Forensic Replay / Trace Analysis | ML & Bias Controls | Key Limitation Relative to ALTFLEX |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Oosthoek (2021)** | Ethereum | Static manual search (26 incidents) | None | None | Non-automated manual collection; cannot scale to multi-chain tracking |
| **Padalkar and Ghura (2023)** | Multi-chain | Static DEFIYIELD REKT snapshot | None | Logistic Regression, Random Forest (metadata only) | Relies on static scraped metadata without execution traces or live ETL updates |
| **Qian et al. (2023)** | Ethereum | Static snapshot (57 attacks, 99 protocols) | Contract-level benchmark | None | One-time release; does not ingest ongoing exploits or train trace classifiers |
| **Beyer (2026)** | Ethereum & EVM | Static 4-year audit + rekt.news snapshot | None | Descriptive audit-gap statistics | Static academic snapshot without live queryable repository or ML classification |
| **Flashot (Cao et al. 2021)** | Ethereum | Case-by-case PoC snapshots | Asset-flow visualization | None | No automated multi-chain ETL, standardized taxonomy, or ML classification |
| **TxSpector (Zhang et al. 2020)** | Ethereum only | Runtime transaction inspection | EVM trace Datalog rules | Rule-based (no ML) | Single-chain only; lacks persistent historical DB or multi-label ML |
| **DeFiRanger (Wu et al. 2021)** | Ethereum only | Live transaction stream | Cash-flow tree semantic lifting | Price-manipulation ML detector | Single-chain runtime monitor; no cross-chain historical catalog or 15-vector schema |
| **DeFiTail (Li et al. 2025)** | Ethereum only | Live cross-contract transactions | Symbolic + data-flow paths | Deep learning (2 classes) | Covers flash loan/access control only; lacks historical metadata DB & interpretability |
| **FlashGuard (Alhaidari et al. 2025b)** | Ethereum mempool | Live mempool monitoring | Function signature inspection | Signature/heuristic runtime | Scoped to non-price flash loans on Ethereum; no multi-chain repository |
| **SolRPDS (Alhaidari et al. 2025a)** | Solana only | Static 4-year dataset | Liquidity pool graph features | Dataset benchmark | Single non-EVM chain and single vector (rug pulls) only |
| **ALTFLEX (Proposed)** | **10+ ETL chains / 5 EVM replay chains** | **Scheduled BullMQ ETL (DefiLlama + DeFiHackLabs)** | **Foundry state-forked PoC replay (`debug_traceTransaction`)** | **Hybrid Unsupervised (GMM/HDBSCAN/IsoForest) + OvR XGBoost, Group/Temporal/LOPO CV** | **Bounded to post-incident DeFi exploits (no pre-deployment scanning or live blocking)** |

### 2.2.2 Explicit Three-Way Structural Fragmentation Motivating ALTFLEX

Synthesizing Sections 2.1 and 2.2.1 reveals a persistent **three-way structural fragmentation** across existing Web3 security tools and datasets:

1. **Static, Non-Updating Empirical Repositories:** Academic datasets (Oosthoek 2021; Padalkar and Ghura 2023; Qian et al. 2023; Beyer 2026) are fixed one-time snapshots that immediately become stale as new cross-chain exploits occur.
2. **Single-Chain Runtime Analyzers Without Historical Persistence:** Transaction-level tools such as TxSpector (Zhang et al. 2020), DeFiRanger (Wu et al. 2021), DeFiTail (Li et al. 2025), and FlashGuard (Alhaidari et al. 2025b) inspect Ethereum transactions transiently without preserving normalized multi-chain incident metadata (`HackIncident`, financial loss, pre-attack audit status) for longitudinal research.
3. **Lack of Standardized Taxonomies and Leak-Free Scarce-Data ML:** Static scanners prevent only a small fraction of real breaches (Chaliasos et al. 2024), prior ML studies rely heavily on synthetic benchmarks or noisy scanner labels (Chu et al. 2023; De Baets et al. 2024), and inconsistent vector naming impedes cross-study benchmarking (Iuliano and Di Nucci 2024).

**Specific Limitation Motivating ALTFLEX:** No reviewed platform unifies a **periodically updated, multi-chain ETL incident repository (10+ chains)** under a **standardized 15-vector taxonomy** with a **deterministic EVM forensic replay engine (5 EVM chains)** and a **leak-free, interpretable hybrid unsupervised/supervised trace-analysis pipeline**. ALTFLEX is engineered specifically to bridge this documented architectural and methodological gap.

### 2.2.3 Two-Dimensional Comparative Benchmarking Framework

To provide strong empirical evidence in Chapter 4, ALTFLEX will be benchmarked along two complementary dimensions:

1. **Algorithmic Benchmarking:** Comparing the primary **Hybrid Unsupervised + OvR XGBoost** pipeline (with and without train-only minority augmentation) against a **Rule-Based Heuristic Baseline**, **OvR Logistic Regression**, **OvR Random Forest**, **OvR HistGradientBoosting**, and **Supervised-Only OvR XGBoost**, plus Stage 1 unsupervised comparisons (**GMM**, **HDBSCAN**, **Hierarchical Ward**, **K-Means**, **DBSCAN**, **Isolation Forest**) on identical leak-free splits using accuracy, macro precision, macro recall, macro F1, PR-AUC, ROC-AUC, MCC, Hamming loss, confusion matrices, and cluster quality indices.
2. **Platform Capability Benchmarking:** Contrasting ALTFLEX's implemented architectural capabilities (scheduled multi-chain ETL, composite/tx-hash deduplication, 15-vector schema, deterministic Foundry replay, interpretable ML trace classification, and interactive dashboard) against existing platforms reviewed in Table 2.1.

---

## 2.3 Theoretical Framework

ALTFLEX is grounded in three complementary theoretical pillars:

1. **Software Architecture and Domain-Driven Design Theory:** Cockburn's (2020) Hexagonal Architecture (Ports and Adapters), Evans' (2003) Domain-Driven Design, and Martin's (2017) Clean Architecture Dependency Rule establish that domain entities (`HackIncident`, `Chain`, `AttackVector`) must remain isolated from databases, external APIs, RPC nodes, and web frameworks. This enables independent unit testing and modular replacement of ingestion or ML adapters.
2. **Data-Intensive Systems Theory:** Kleppmann's (2017) principles of idempotent ingestion and retry resilience alongside Sadalage and Fowler's (2012) polyglot persistence justify combining PostgreSQL 16 (relational ACID storage for normalized incidents and provenance) with Redis 7 / BullMQ (in-memory transient worker queues) and composite/transaction-hash deduplication.
3. **Hybrid Unsupervised Representation and Ensemble Learning Theory:** Breiman's (2001) Random Forests and Friedman's (2001) Gradient Boosting Machines (operationalized via XGBoost by Chen and Guestrin 2016) establish that ensembles of shallow regularized trees achieve strong tabular generalization while retaining feature-level interpretability. Augmenting these ensembles with Stage 1 probabilistic **Gaussian Mixture Models** (Bishop 2006), density-based **HDBSCAN** (Campello et al. 2013), and **Isolation Forest** anomaly scoring (Liu et al. 2008)—fitted strictly within training folds—addresses overlapping multi-label exploit mechanics and unseen-exploit novelty detection under scarce labeled data (Chalé and Bastian 2022; Wolf et al. 2024).

```mermaid
flowchart TB
    A["Software & Data Systems Theory\n(Cockburn 2020; Evans 2003; Martin 2017;\nKleppmann 2017; Sadalage & Fowler 2012)"] --> D["ALTFLEX Architecture\nHexagonal Isolation, Idempotent Multi-Chain ETL,\n& Deterministic Foundry Replay"]
    B["Unsupervised & Novelty Theory\n(GMM Soft Posteriors; HDBSCAN Density;\nIsolation Forest Anomaly Scoring)"] --> D
    C["Ensemble & Scarce-Data ML Theory\n(Breiman 2001; Friedman 2001; Chen & Guestrin 2016;\nChale & Bastian 2022; Engelen et al. 2021)"] --> D
```

**Figure 2.1:** Theoretical Framework Map Connecting Software Engineering, Data Systems, Unsupervised Discovery, and Scarce-Data Ensemble Learning.

---

## 2.4 Conceptual Framework

The study adopts an **Input–Process–Output (IPO) Model with Continuous Feedback Loops**, structured so evaluation results inform iterative pipeline refinement without contaminating held-out test partitions.

```mermaid
flowchart LR
    I["INPUTS\n• DefiLlama Hacks API\n• DeFiHackLabs PoCs\n• 15-Vector / 10-Pattern Schema\n• 5 EVM Archive RPC Nodes"] --> P["PROCESSES\n1. Scheduled BullMQ ETL & Deduplication\n2. Foundry State-Forked Trace Replay\n3. 28->26 Feature Extraction & Audit\n4. Leak-Free Hybrid Unsupervised + OvR ML\n5. Next.js Interactive Dashboard"]
    P --> O["OUTPUTS\n• Normalized PostgreSQL Incident DB\n• Multi-Chain Analytics Dashboard\n• Multi-Label Exploit Classifications\n• Cluster & Novelty Anomaly Reports"]
    O --> F["FEEDBACK LOOP\n• Group/Temporal/LOPO Error Analysis\n• Label Provenance Audits\n• Descriptive SUS & Data Quality Feedback"]
    F --> P
```

**Figure 2.2:** ALTFLEX Input–Process–Output (IPO) Conceptual Framework with Continuous Feedback Loop.

**Table 2.2: Conceptual Framework Components and Operational Details**

| Component | Technical Details |
| :--- | :--- |
| **Inputs** | Raw JSON incident feeds from DefiLlama Hacks API; Solidity PoC files and metadata from DeFiHackLabs; standardized 15-vector / 10-pattern domain schema; archive RPC state snapshots for Ethereum, BNB Chain, Polygon, Arbitrum, and Base. |
| **Processes** | (1) Scheduled BullMQ extraction, Zod normalization, composite/tx-hash deduplication into PostgreSQL 16; (2) Foundry `forge`/`cast` replay and `debug_traceTransaction` extraction of 28 raw fields; (3) volatile metadata suppression (`28 -> 26` / `25`), leak-free `log1p + RobustScaler`, Stage 1 GMM/HDBSCAN/IsolationForest fitting, and Stage 2 OvR XGBoost & baseline benchmarking; (4) Next.js 15 dashboard rendering via Fastify 5 BFF. |
| **Outputs** | Unified multi-chain incident repository; searchable web analytics dashboard; per-incident multi-label exploit classifications, probability scores, gain-based feature attributions, and unsupervised novelty/cluster assignments. |
| **Feedback Loop** | Confusion-matrix error inspection, Engelen et al. (2021) provenance audits, and descriptive SUS / data-completeness practitioner evaluations guide normalization rules, dashboard UX refinements, and training-fold re-calibration. |
