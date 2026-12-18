# APPENDICES

---

## Appendix A: Reproducible Foundry PoC Replay Registry Schema & Starter Table

To satisfy Prof. Maurat's eighth recommendation, every replayed exploit incident used by Engine $\beta$ and the Exploit Pattern Recognizer is cataloged using the schema below. The complete 120+ incident registry is exported alongside the extracted feature dataset from Engine $\beta$'s PostgreSQL provenance table.

**Table A.1: Reproducible Foundry PoC Replay Registry Schema (Representative Entries)**

| `EVD_ID` | Protocol | Chain | Date (UTC) | DeFiHackLabs PoC Path | Fork Block | Archive RPC Requirement | Primary `tx_hash` | DefiLlama ID | Verified Patterns | Label Verification | Known Replay Limits |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `EVD-001` | *Cataloged from DB* | Ethereum | `YYYY-MM-DD` | `src/test/YYYY-MM/<File>.sol` | `block - 1` | Ethereum Archive RPC | `0x...` | `dl-...` | Flash Loan; Oracle Manipulation | Dual-reviewer + trace check | Requires archival pre-attack pool reserves; 60 s RPC timeout |
| `EVD-002` | *Cataloged from DB* | BNB Chain | `YYYY-MM-DD` | `src/test/YYYY-MM/<File>.sol` | `block - 1` | BSC Archive RPC | `0x...` | `dl-...` | Reentrancy; Logic Error | Dual-reviewer + trace check | Archive state pruning on free-tier public nodes |
| `EVD-003` | *Cataloged from DB* | Polygon / Arbitrum / Base | `YYYY-MM-DD` | `src/test/YYYY-MM/<File>.sol` | `block - 1` | Chain Archive RPC | `0x...` | `dl-...` | Access Control; Delegatecall Injection | Dual-reviewer + trace check | Proxy implementation slots resolved at exact fork height |

*Implementation Note:* When executing `ml-engineering/altflex_ml/run_benchmark.py --data <csv>`, ensure the input CSV contains `incident_id`, `protocol_group`, `incident_date`, `tx_hash`, `chain_name`, all 28 extracted feature columns, and all 10 binary exploit-pattern columns so `audit_exploit_dataset()` verifies full provenance automatically.

---

## Appendix B: System Usability Scale (SUS) & Data Completeness Evaluation Instrument

### B.1 Participant Eligibility & Session Protocol

- **Group 1 — IT & Cybersecurity Practitioners ($n = 5\text{–}8$):** Must have verifiable professional, academic, or research experience in blockchain/smart-contract security, cybersecurity auditing, software architecture, or data engineering.
- **Group 2 — Target End-Users ($n = 5\text{–}8$):** Web3 security researchers, BSCS-ML/BSCS-DF students, or DeFi developers.
- **Session Flow (25–30 min):** (1) 3-minute briefing and voluntary informed consent, (2) 15–20 minute guided walkthrough completing Tasks T1–T5 below, (3) 10-minute anonymized questionnaire.

### B.2 Guided Walkthrough Tasks

- **T1 (Multi-Chain Filtering):** Filter the ALTFLEX dashboard to display exploits on two selected chains (e.g., Ethereum and BNB Chain) within a specified date range and Attack Vector.
- **T2 (Provenance Inspection):** Open a `HackIncident` detail view and verify its preserved DefiLlama loss metadata, DeFiHackLabs PoC reference, and pre-deployment audit status.
- **T3 (Trend Analytics):** Interpret aggregated loss and attack-frequency charts to identify the top two Attack Vectors in the filtered subset.
- **T4 (Forensic Trace & Pattern Report):** Inspect a replayed EVM execution trace summary, its multi-label Exploit Pattern probabilities, and top structural feature attributions.
- **T5 (Unsupervised Discovery & Novelty):** Review an incident's GMM cluster assignment and Isolation Forest anomaly severity score and explain what structural behavior triggered the flag.

### B.3 Survey Items (5-Point Likert Scale: 1 = Strongly Disagree, 5 = Strongly Agree)

**Part I — Standard 10-Item System Usability Scale (Brooke 1996)**
1. I think that I would like to use this system frequently.
2. I found the system unnecessarily complex.
3. I thought the system was easy to use.
4. I think that I would need the support of a technical person to be able to use this system.
5. I found the various functions in this system were well integrated.
6. I thought there was too much inconsistency in this system.
7. I would imagine that most people would learn to use this system very quickly.
8. I found the system very cumbersome to use.
9. I felt very confident using the system.
10. I needed to learn a lot of things before I could get going with this system.

**Part II — Supplementary Data Completeness & Analytical Clarity Items (5-Point Likert)**
11. The normalized 15-category Attack Vector taxonomy is clear and consistent across chains.
12. Source provenance links (DefiLlama and DeFiHackLabs) make incident records verifiable.
13. The separation between metadata indexing (10+ chains) and EVM trace simulation (5 chains) is clearly communicated.
14. The structural EVM trace attributions help me understand why an Exploit Pattern label was assigned.
15. The unsupervised cluster/novelty indicators provide useful context when inspecting unfamiliar exploits.

### B.4 Scoring & Interpretation Rule

Compute each participant's SUS score ($0\text{–}100$) as $2.5 \times [\sum_{\text{odd}} (x_i - 1) + \sum_{\text{even}} (5 - x_i)]$, report sample mean, standard deviation, and per-item descriptive statistics for Part I and Part II separately, and interpret mean SUS against Bangor et al. (2009) ($> 68$ = above average). Findings are restricted strictly to descriptive usability feedback.

---

## Appendix C: Direct Responses to Panelist Probing Questions (Prof. Maurat's 5 Questions)

1. **How many verified examples exist per category out of 120 samples, and how is evaluation reliability shown?**  
   Exact per-class positive counts (derived from the corpus and Table 3.2) range from 10 (Delegatecall Injection) and 12 (Self-Destruct) up to 29 (Logic Error) and 32 (Flash Loan), totaling 195 multi-label assignments. Reliability is demonstrated not via Macro F1 alone, but via **PR-AUC**, **ROC-AUC**, **MCC**, **Hamming loss**, **Brier score**, per-class confusion matrices, **hybrid unsupervised cluster representations** (GMM/HDBSCAN), and **train-only minority augmentation** ablations evaluated strictly on 100% real held-out data.
2. **How were the 120 incidents selected, and can a reproducible list be provided?**  
   Incidents were selected via four deterministic criteria (2016–2025 DeFi breach, deployed on the 5 archive-accessible EVM chains, passing Foundry PoC replay, and clean `debug_traceTransaction` extraction). The reproducible registry schema and provenance links are formalized in **Appendix A** and exported directly by the pipeline.
3. **What counts as one sample, and how are multiple PoCs/transactions prevented from leaking across train/test?**  
   One sample equals **one unique verified exploit incident (`incident_id`)** mapped to **one primary exploit execution trace (`tx_hash`)**. Auxiliary helper transactions are excluded as separate rows, and `IncidentProtocolGroupKFold` enforces both `incident_id` and `protocol_group` isolation across all folds, verified by automated unit tests (`test_leakage_audit.py`).
4. **How were the ten exploit labels assigned and verified?**  
   Initial labels are normalized from DefiLlama and DeFiHackLabs post-mortem records and independently verified by two team reviewers against the replayed Foundry EVM trace mechanics (e.g., confirming recursive depth, `DELEGATECALL`, `SELFDESTRUCT`, or oracle-before-swap patterns) in accordance with Engelen et al.'s (2021) pipeline-auditing protocol.
5. **How do you test generalization to unseen incidents or protocols rather than pattern memorization?**  
   First, volatile metadata (`loss_amount_log`, `chain_id`) is dropped (`28 -> 26` / `25` features). Second, **Temporal Holdout** (earliest 80% -> newest 20%) and **Leave-One-Protocol-Group-Out (LOPO)** explicitly test unseen future exploits and unseen protocols. Third, Stage 1 **Isolation Forest** and **HDBSCAN** provide unsupervised novelty scoring for structurally out-of-distribution attacks without claiming guaranteed zero-day detection.
