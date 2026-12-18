# CHAPTER 1: INTRODUCTION

Decentralized Finance (DeFi) has evolved into a global financial ecosystem in which smart contracts—self-executing programs deployed on distributed ledgers—automate lending, decentralized exchange, liquidity provisioning, and cross-chain asset bridging without traditional intermediaries (Werner et al. 2022; Capponi et al. 2023). By automating settlement across permissionless blockchains such as Ethereum, BNB Chain, Polygon, Arbitrum, and Solana, DeFi protocols manage billions of dollars in total value locked (TVL). However, the same immutability and permissionless composability that power DeFi also magnify the consequences of software flaws and economic design weaknesses: once an exploit transaction executes and funds are transferred, transaction finality makes unilateral recovery extremely difficult (Oosthoek 2021; Zhou et al. 2023).

High-impact security breaches illustrate the persistent severity of these threats. Documented DeFi and cross-chain incidents—including the Ronin Bridge compromise ($625 million, March 2022), the Nomad Bridge exploit ($190 million, August 2022), the Euler Finance flash-loan attack ($197 million, March 2023), and the Curve Finance reentrancy breach ($61 million, July 2023)—demonstrate that both newly launched and established protocols remain vulnerable to complex on-chain exploits (Chainalysis 2023; Immunefi 2025). Industry trackers reported approximately $3.4 billion in broader cryptocurrency theft and roughly $680 million in pure DeFi protocol losses during 2025 alone (Immunefi 2025; Mexico Business News 2025).

Despite the financial scale of these incidents, security researchers and protocol teams still lack a unified, periodically updated, and programmatically queryable multi-chain exploit intelligence platform. Existing public resources such as DefiLlama (2024a) and block explorers provide valuable raw event listings or single-transaction views, yet they remain fragmented across networks, omit standardized attack-vector taxonomies, and do not connect historical incident metadata with reproducible execution-trace analysis. Security analysts routinely piece together post-mortem blogs, audit PDFs, and community GitHub proofs-of-concept manually—a slow, error-prone workflow that limits empirical security research, particularly in academic and developing-country settings without access to commercial threat-intelligence feeds (Atzei et al. 2017; Chaliasos et al. 2024).

To bridge this gap, this study proposes **ALTFLEX**, a periodically updated multi-chain Web3 exploit intelligence platform that unifies historical incident indexing with deterministic Ethereum Virtual Machine (EVM) trace replay and interpretable machine learning pattern analysis.

---

## 1.1 Background of the Study

The need for ALTFLEX stems from two converging developments in blockchain security: the increasing structural complexity of DeFi exploits and the persistent fragmentation of empirical incident data (Li et al. 2020; Zhou et al. 2023). Early smart contract security research focused on single-contract coding errors exemplified by the 2016 DAO reentrancy attack, which drained approximately $60 million worth of Ether and catalyzed the foundational vulnerability taxonomy by Atzei et al. (2017). Subsequent surveys confirmed that no single static or symbolic analysis tool provides complete coverage across all smart contract vulnerability classes (Tolmach et al. 2021; Ivanov et al. 2023).

Over time, DeFi exploits shifted beyond isolated syntactic bugs toward multi-contract economic and business-logic attacks. Flash loans enable adversaries to borrow uncollateralized capital, distort automated market maker (AMM) spot prices or collateral valuations, and repay the loan within a single atomic transaction (Oosthoek 2021; Wu et al. 2021). Cross-chain bridges have similarly introduced multi-layered trust boundaries spanning source chains, off-chain relayers, and destination contracts (Azad et al. 2025). Empirical evaluations show that existing automated static analyzers detect only a small fraction of real-world DeFi breaches—preventing approximately 8% of historical dollar losses in a 127-incident benchmark—because they inspect code syntax in isolation rather than cross-contract economic interactions (Chaliasos et al. 2024; Pérez and Livshits 2021).

Simultaneously, the empirical artifacts needed to study these incidents remain scattered across incompatible formats. Protocols publish narrative post-mortems on Medium, security auditors release PDF advisories, aggregators such as DefiLlama (2024b) track financial loss metadata, and community repositories such as DeFiHackLabs (SunWeb3Sec 2023) host executable Foundry proof-of-concept (PoC) reproductions. Because each source uses different protocol spellings, chain identifiers, and ad-hoc attack labels, academic researchers often spend substantial effort manually compiling static snapshots that become outdated shortly after publication (Qian et al. 2023; Chu et al. 2023; Beyer 2026).

In traditional cybersecurity, Extract-Transform-Load (ETL) pipelines normalize heterogeneous threat feeds into shared schemas for longitudinal querying (Kleppmann 2017; OASIS 2021). Software engineering principles—specifically Cockburn's (2020) Hexagonal Architecture, Evans' (2003) Domain-Driven Design, and Martin's (2017) Clean Architecture—provide proven structural boundaries for decoupling domain entities (`HackIncident`, `Chain`, `AttackVector`) from volatile external APIs, RPC nodes, and storage engines. Applying these engineering foundations together with reproducible Foundry trace replay and leak-free machine learning enables a unified post-incident research platform without overclaiming real-time attack prevention.

---

## 1.2 Statement of the Problem

While billions of dollars have been lost to DeFi exploits across multiple blockchains, security researchers, auditors, and academic practitioners lack an integrated, reproducible platform that connects standardized multi-chain incident metadata with deterministic EVM execution-trace analysis. Existing incident trackers lack cross-source deduplication and machine-readable trace linkage, static vulnerability scanners miss economically driven logic exploits, and prior machine learning benchmarks rely heavily on artificial contract suites rather than audited real-world exploit traces (Chu et al. 2023; Chaliasos et al. 2024). Consequently, cross-chain trend analysis and data-driven pattern recognition remain labor-intensive and difficult to reproduce.

Specifically, this study addresses the following five research questions:

1. **RQ1 (Taxonomy Standardization):** How can heterogeneous DeFi exploit records from disparate public repositories be normalized into a unified, machine-readable domain taxonomy across multiple blockchain networks?
2. **RQ2 (Automated Data Ingestion and Deduplication):** How can a scheduled Extract-Transform-Load (ETL) pipeline periodically ingest, deduplicate, and validate multi-source exploit records while preserving source provenance?
3. **RQ3 (Multi-Chain Analytics Interface):** How can an interactive web dashboard enable researchers and security practitioners to filter, search, and analyze historical exploit trends across attack vectors, blockchain networks, financial losses, and pre-deployment audit statuses?
4. **RQ4 (Execution-Trace Pattern Analysis and Bias Mitigation):** How effectively can a hybrid unsupervised and supervised machine learning pipeline trained on structural EVM execution-trace features identify and group on-chain exploit patterns across diverse attacks while preventing dataset leakage and scarce-class bias?
5. **RQ5 (Empirical Performance and System Usability):** What is the empirical performance of the proposed machine learning pipeline relative to rule-based and alternative algorithmic baselines across accuracy, precision, recall, F1-score, confusion matrices, PR-AUC, ROC-AUC, and MCC, and how do cybersecurity practitioners and target end-users rate the platform's usability and data completeness?

---

## 1.3 Objectives of the Study

### General Objective

To design, develop, and evaluate **ALTFLEX**, a periodically updated multi-chain Web3 exploit intelligence platform that unifies historical incident metadata and automates interpretable EVM execution-trace pattern analysis.

### Specific Objectives

To answer RQ1 through RQ5 directly, each specific objective is scoped to a single primary engineering or evaluation activity:

1. **Standardize Exploit Taxonomy:** Define a domain-driven data schema (`HackIncident`, `Chain`, `AttackVector`) supporting 15 standardized database attack-vector categories and 10 on-chain machine learning exploit-pattern classes.
2. **Automate Data Collection:** Implement a scheduled BullMQ ETL pipeline that periodically fetches, normalizes, and deduplicates exploit records from the DefiLlama Hacks API and the DeFiHackLabs repository into PostgreSQL while preserving source provenance.
3. **Develop Interactive Analytics Dashboard:** Build a Next.js web interface supporting multi-attribute filtering (by blockchain network, attack vector, financial loss range, time period, and pre-deployment audit status) and longitudinal trend visualization.
4. **Construct Execution-Trace Pattern Pipeline:** Develop an interpretable hybrid unsupervised and supervised machine learning pipeline trained strictly on non-volatile structural EVM execution-trace features extracted from Foundry state-forked PoC replays, incorporating incident-level leakage controls.
5. **Evaluate Model Performance and System Usability:** Benchmark the proposed machine learning pipeline against a rule-based heuristic and alternative algorithms using accuracy, macro-averaged precision, macro-averaged recall, macro-averaged F1-score (targeting $\ge 0.80$), PR-AUC, ROC-AUC, MCC, Hamming loss, confusion matrices, and unsupervised cluster metrics, and evaluate platform usability with IT/cybersecurity practitioners and target end-users using the System Usability Scale (SUS).

### Justification for the $\ge 0.80$ Macro-Averaged F1-Score Target

Multi-label DeFi exploit datasets exhibit pronounced class imbalance: frequent vectors such as Flash Loan and Logic Error occur substantially more often than rare vectors such as Delegatecall Injection or Self-Destruct (Zhou et al. 2023). Accuracy or micro-averaged F1-score can appear artificially high when a classifier performs well only on majority classes while failing on rare exploits. In contrast, macro-averaged F1-score computes the unweighted arithmetic mean of per-class F1-scores across all 10 exploit-pattern categories, giving rare patterns equal weight to common ones. Setting $\ge 0.80$ as the minimum target benchmark establishes a rigorous engineering threshold requiring balanced precision and recall across underrepresented attack classes rather than majority-class dominance, consistent with scarce-data cybersecurity evaluation guidelines (Chalé and Bastian 2022; Zouhri and Idri 2024).

---

## 1.4 Significance of the Study

This study offers practical and academic value to three primary stakeholder groups within clearly bounded post-incident intelligence capabilities:

- **Web3 Security Researchers and Academic Institutions:** ALTFLEX provides a freely accessible, periodically updated, and normalized multi-chain exploit repository linked to reproducible Foundry trace features. This eliminates repetitive manual scraping across disparate reports and lowers barriers to empirical Web3 security research, particularly for universities and analysts without access to commercial threat-intelligence subscriptions (Chu et al. 2023; Chaliasos et al. 2024).
- **DeFi Protocol Engineers and Security Auditors:** Rather than serving as a real-time mempool blocker or pre-deployment code scanner, ALTFLEX provides structured post-incident intelligence. Engineering and audit teams can examine historical exploit frequencies across chains, inspect relationships between pre-deployment audit status and documented breaches, and review structural EVM trace indicators driving each pattern classification.
- **Cybersecurity Educators and Computer Science Students:** The web dashboard and modular open-source pipeline serve as a reproducible instructional reference connecting blockchain forensics, ETL data engineering, unsupervised clustering, and leak-free multi-label machine learning on real-world security incidents.

---

## 1.5 Scope and Delimitations

### 1.5.1 System Component and Network Scope

To maintain clear architectural boundaries, ALTFLEX explicitly separates metadata indexing (**Engine $\alpha$**) from deterministic transaction replay and machine learning pattern analysis (**Engine $\beta$** and the **Exploit Pattern Recognizer**). Operationally, **real-time** in this study denotes **periodically updated, low-latency scheduled ingestion** (automated BullMQ polling intervals) paired with **asynchronous on-demand trace replay**—not sub-second mempool attack interception.

**Table 1.1: Module-to-Network and Functional Scope Mapping**

| System Module | Supported Blockchain Networks | Incident / Category Scope | Primary Function |
| :--- | :--- | :--- | :--- |
| **Engine $\alpha$ (ETL Pipeline & Hacks Dashboard)** | 10+ networks (Ethereum, BNB Chain, Polygon, Arbitrum, Solana, Avalanche, Fantom, Base, Optimism, Gnosis, and additional DefiLlama-indexed chains) | All 15 standardized Attack Vector categories (2016–2025) | Periodic BullMQ ingestion from DefiLlama Hacks API and DeFiHackLabs, Zod normalization, composite/tx-hash deduplication, and interactive web analytics |
| **Engine $\beta$ (Forensic Simulation Engine)** | Strictly 5 EVM-compatible networks with archive RPC access (Ethereum, BNB Chain, Polygon, Arbitrum, Base) | Verified reproducible Foundry PoCs from DeFiHackLabs | State-forked transaction replay (`forge` / `cast`) via `debug_traceTransaction` and extraction of 28 raw trace/metadata fields |
| **Exploit Pattern Recognizer (ML Module)** | Strictly the same 5 EVM-compatible networks | 10 on-chain Exploit Pattern categories (excluding 5 off-chain/revert categories) | Leak-free preprocessing (26 non-volatile / 25 pure structural features), unsupervised discovery/novelty scoring, and multi-label pattern classification |

### 1.5.2 Mapping of the 15 Attack Vectors to the 10 ML Exploit Patterns

Every exploit pattern recognized by the machine learning module is one of ALTFLEX's 15 database Attack Vector categories, whereas five database categories are retained in PostgreSQL and the dashboard but intentionally excluded from single-transaction EVM trace modeling because they lack a distinctive structural execution-trace signature.

**Table 1.2: Standardized 15 Attack Vector Taxonomy vs. 10 ML Exploit Pattern Scope**

| # | Attack Vector (Engine $\alpha$ DB) | Included in ML Module (Engine $\beta$)? | Technical Inclusion / Exclusion Rationale |
| :---: | :--- | :---: | :--- |
| 1 | **Access Control** | Yes | Leaves distinct privileged-call, storage-mutation, and ownership-override footprints in EVM traces |
| 2 | **Flash Loan** | Yes | Exhibits uncollateralized borrow/repay signatures, high call counts, and elevated gas usage |
| 3 | **Oracle Manipulation** | Yes | Exhibits oracle-read sequences preceding AMM swaps and reserve imbalances |
| 4 | **Reentrancy** | Yes | Produces recursive call loops and elevated call-stack depth before state updates finalize |
| 5 | **Arithmetic Overflow** | Yes | Generates extreme token balance mutations and anomalous arithmetic state transitions |
| 6 | **Front-Running** | Yes | Shows swap-heavy execution patterns and mempool ordering/revert interaction artifacts |
| 7 | **Delegatecall Injection** | Yes | Exhibits unconstrained `DELEGATECALL` opcodes mutating caller storage context |
| 8 | **Self-Destruct** | Yes | Contains explicit `SELFDESTRUCT` and contract creation (`CREATE`/`CREATE2`) opcode signatures |
| 9 | **Logic Error** | Yes | Manifests through anomalous `SSTORE`/`SLOAD` ratios and multi-contract invariant violations |
| 10 | **Bridge Exploit** | Yes | Leaves cross-contract validation, signature-check, and high-transfer trace footprints |
| 11 | **Phishing** | No (Excluded) | Relies on off-chain social engineering; resulting transactions use valid user signatures along normal transfer paths |
| 12 | **Rug Pull** | No (Excluded) | Insider liquidity/token withdrawals appear structurally identical to authorized administrative transfers in single-tx EVM traces |
| 13 | **DAO Governance** | No (Excluded) | Malicious proposals execute through legitimate governance contract logic using valid voting/proposal calls |
| 14 | **Replay Attack** | No (Excluded) | Resubmitting a signed transaction across contexts produces an execution trace structurally identical to the original valid call |
| 15 | **Denial of Service (DoS)** | No (Excluded) | Typically manifests as reverted or gas-exhausted transactions that fail to mutate on-chain state cleanly |

### 1.5.3 Delimitations of the Study

1. **Post-Incident Scope Only:** ALTFLEX analyzes documented historical DeFi exploit incidents from DefiLlama and DeFiHackLabs spanning 2016 to 2025. It does not perform pre-deployment smart contract source-code auditing, static vulnerability scanning, or skill-file safety scanning.
2. **No Mempool Prevention or Early-Warning Claims:** The platform does not intercept pending mempool transactions or prevent zero-day attacks in real time. Unsupervised anomaly scoring flags structurally unusual post-incident traces for analyst inspection rather than blocking live transactions.
3. **EVM Delimitation for Replay and ML:** Non-EVM networks such as Solana are indexed in Engine $\alpha$'s metadata catalog and dashboard, but deterministic Foundry trace replay and ML pattern analysis are bounded strictly to the five archive-accessible EVM networks listed in Table 1.1.
4. **Generalization Boundaries:** Because reproducible PoC corpora are inherently finite (120 baseline incidents, expanded with audited real traces and train-only minority supplementation in Thesis 2), generalization to unseen protocols and newer exploits is empirically bounded and explicitly tested via temporal holdout and leave-one-protocol-group-out validation rather than assumed.
5. **Non-Advisory Use:** The platform is designed strictly for academic research and security intelligence; its outputs do not constitute financial, investment, or legal advice.

---

## 1.6 Definition of Terms

All technical terms below are arranged alphabetically and defined operationally as implemented in ALTFLEX:

1. **Archive RPC Node:** A blockchain full-node endpoint retaining historical state trie snapshots at past block heights, queried by ALTFLEX's Engine $\beta$ via JSON-RPC (`debug_traceTransaction`) to replay historical exploits on Ethereum, BNB Chain, Polygon, Arbitrum, and Base.
2. **Attack Vector:** One of 15 standardized exploit classifications stored in ALTFLEX's PostgreSQL `HackIncident` schema to categorize documented DeFi breaches across all indexed networks.
3. **BullMQ:** The Redis-backed Node.js job queue orchestrating ALTFLEX's scheduled ETL synchronization workers and asynchronous forensic simulation tasks with exponential-backoff retries.
4. **Deduplication Key:** The composite record-matching rule (`normalized_protocol_name + utc_incident_date + canonical_chain_id`), supplemented by primary transaction hashes and canonical source identifiers, used by Engine $\alpha$ to merge overlapping DefiLlama and DeFiHackLabs entries without losing provenance.
5. **DefiLlama Hacks API:** The public JSON endpoint periodically polled by Engine $\alpha$ to extract incident dates, protocol names, blockchain identifiers, financial losses, and coarse classification metadata.
6. **DeFiHackLabs:** The community-maintained SunWeb3Sec GitHub repository supplying both incident metadata and executable Foundry Solidity proofs-of-concept replayed by Engine $\beta$.
7. **Domain-Driven Design (DDD):** The software design practice applied in ALTFLEX's `@aegis/core` package to model domain entities (`HackIncident`, `Chain`, `AttackVector`) in security researchers' ubiquitous language, separated into analytics and forensics bounded contexts.
8. **Engine $\alpha$ (Exploit Analytics Engine):** The TypeScript/BullMQ subsystem that periodically ingests, normalizes, deduplicates, and validates multi-chain exploit metadata across 10+ blockchains into PostgreSQL 16.
9. **Engine $\beta$ (Forensic Simulation Engine):** The TypeScript/`viem`/Foundry subsystem that forks historical EVM states at `exploit_block - 1`, replays DeFiHackLabs PoCs, and extracts execution-trace feature vectors.
10. **Ethereum Virtual Machine (EVM) Execution Trace:** The step-by-step runtime call tree (`callTracer` / opcode log) returned by `debug_traceTransaction` during a forked replay, capturing gas consumption, call depth, internal transactions, storage mutations, and opcode counts.
11. **Exploit Pattern:** One of 10 on-chain exploit categories (a strict subset of the 15 Attack Vectors) predicted by ALTFLEX's machine learning module from structural EVM execution-trace features.
12. **Exploit Pattern Recognizer:** ALTFLEX's Python 3.13 machine learning service combining leak-free `RobustScaler` preprocessing, unsupervised structural discovery/novelty scoring, and One-vs-Rest multi-label classification.
13. **Foundry (`forge` / `cast`):** The Ethereum smart contract toolchain executed programmatically by Engine $\beta$ to fork target EVM chains at historical block heights and capture deterministic exploit traces.
14. **Gaussian Mixture Model (GMM):** The primary Stage 1 unsupervised probabilistic clustering model used in ALTFLEX to compute soft cluster posterior probabilities over overlapping structural EVM trace behaviors.
15. **HDBSCAN (Hierarchical Density-Based Spatial Clustering of Applications with Noise):** The Stage 1 density-based clustering algorithm used to discover variable-density exploit groupings and isolate structurally rare or anomalous traces as noise (`-1`).
16. **Hexagonal Architecture (Ports and Adapters):** The architectural pattern enforced across ALTFLEX's Turborepo monorepo so inner domain entities and Zod schemas remain decoupled from PostgreSQL, Redis, Fastify, RPC, and Python adapters.
17. **Incident-Level Group Cross-Validation:** ALTFLEX's leak-free validation protocol (`IncidentProtocolGroupKFold`) ensuring that all traces or PoCs linked to the same `incident_id` or `protocol_group` never appear simultaneously in training and evaluation partitions.
18. **Isolation Forest:** The Stage 1 unsupervised ensemble anomaly detector used in ALTFLEX to assign a continuous structural novelty score flagging potentially unseen or zero-day exploit behaviors without requiring prior labels.
19. **Macro-Averaged F1-Score:** The unweighted mean of F1-scores across all 10 Exploit Pattern classes, serving as ALTFLEX's primary balanced classification metric (target $\ge 0.80$) so rare classes count equally with common ones.
20. **One-vs-Rest (OvR) Multi-Label Classification:** The classification strategy that trains one independent binary classifier per Exploit Pattern so a single exploit transaction can simultaneously receive multiple applicable labels (e.g., Flash Loan and Reentrancy).
21. **Proof-of-Concept (PoC):** An executable Foundry test script sourced from DeFiHackLabs that deterministically reproduces a historical exploit transaction against a forked blockchain state.
22. **Real-Time (Operational Definition):** In ALTFLEX, periodically updated scheduled ETL synchronization (hourly DefiLlama polling and 6-hour DeFiHackLabs polling) combined with asynchronous on-demand EVM trace replay within bounded worker timeouts.
23. **`RobustScaler`:** The median- and interquartile-range (IQR) scaling transformer fitted strictly inside each training fold after `log1p` transformation to prevent extreme gas or balance outliers from distorting distance-based unsupervised models and linear baselines.
24. **System Usability Scale (SUS):** The standardized 10-item, five-point Likert usability questionnaire administered to IT/cybersecurity practitioners and target end-users after a guided dashboard walkthrough to collect descriptive usability feedback.
25. **Volatile Metadata Suppression:** The explicit removal of `loss_amount_log` and `chain_id` from the 28 extracted variables before ML training and clustering, yielding a 26-feature non-volatile set (and a 25-feature pure structural ablation set without `pre_audit_status`) to prevent models from memorizing financial size or chain identity.
