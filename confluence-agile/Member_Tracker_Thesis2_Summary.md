# Member Tracker Thesis 2 (Artificial Ledger) — Complete Tab Summary

Source Workbook: `Member Tracker Thesis 2 (Artificial Ledger).xlsx`

## 1. Overview

| Field | Value |
| :--- | :--- |
| **Project Title:** | ALTFLEX: A REAL-TIME MULTI-CHAIN WEB3 EXPLOIT INTELLIGENCE  PLATFORM |
| **Course:** | Thesis 2 — AY 2026–2027 |
| **Year & Block:** | COM232 |
| **Panelists:** | Elizeo Q. Ramirez  \|  Elsie V. Isip  \|  John Ivan C. Maurat |
| **Adviser / Capstone Prof:** | Dr. Armida P. Salazar |
| **Thesis 1 Defense:** | October 5, 2026  ✓  Done (Passed with Major Revisions) |
| **Thesis 2 Defense:** | Thesis 2 Final Defense: TBA (Target Weeks 11–13.5) |

### Group Members & Roles

| # | Member | Role | Enrollment | Latest Tasks Assigned | Status | Notes |
| :---: | :--- | :--- | :--- | :--- | :---: | :--- |
| 1 | Buno, Anthonee Kriel S. | Blockchain Engineer / Analytics Engineer | Cleared & Enrolled | Engine α ETL polling/deduplication specs, 10+ vs. 5 chain alignment, PoC replay registry & archive RPC docs | In Progress | Active member — Ch. 1.5 & Ch. 3.3 updated; PoC registry schema ready |
| 2 | Dalida, Nicko Nehcterg M. | Documentation / Blockchain Developer | Cleared & Enrolled | Ch. 1 & 2 revisions (SOP RQs, SMART objectives, thematic RRL synthesis, operational definitions, ACM citations) | In Progress | Active member — Ch. 1–2 revised in docs/revised-manuscript/ |
| 3 | Dela Rama, Rinoah Venedict B. | Blockchain Developer | Cleared & Enrolled | Foundry PoC replay verification, fork-block & tx-hash provenance audit, Engine β trace extraction check | In Progress | Active member — Appendix A replay registry & trace audit underway |
| 4 | Glodo, Jannah Cleine T. | Documentation / Machine Learning Engineer | Cleared & Enrolled | Ch. 3 methodology-only cleanup, Dr. Salazar domain-adapted RRL, 28-vs-26 feature docs, SUS protocol & benchmarks | In Progress | Active member — Ch. 3 methodology & SUS instrument finalized |
| 5 | Talosig, Jay Arre P. | Project Manager / Machine Learning Engineer | Cleared & Enrolled | Hybrid Unsupervised + Supervised ML pipeline (altflex_ml), Group/Temporal/LOPO CV, compliance tracker, README & .gitignore | In Progress | Active member — altflex_ml tests passing; dry-run benchmark verified |

### Sprint & Verification Summary

- THESIS 2 SPRINT STATUS SUMMARY (Synced with Consultation Log 2 & Panel Compliance)
- Current Sprint: SPR 2 -> SPR 3 (Ch. 1–3 Major Revisions + Leak-Free Hybrid ML Pipeline)
- Completed Artifacts: Revised Ch. 1–3, Ch. 4–5 Scaffolds, ACM Refs, altflex_ml Package + Leakage Tests, .gitignore & README
- Next Milestone: Live DeFiHackLabs CSV Benchmark Execution (Ch. 4) & Practitioner SUS Evaluation Sessions
- Verification Results: 7/7 ML Leakage-Audit Tests PASSED \| 12/12 Notebook Cells Executed \| Manuscript & DOCX Audit PASSED (0 IEEE brackets, 0 Ch. 3 score leaks)
- Panel Compliance Progress: 37/40 For Reviewing (Ch. 1–3, ACM Refs, Appendices & altflex_ml ready); 3/40 In Progress (Ch. 4 live CSV runs & SUS evaluation)

## 2. Thesis 2 Timeline

| # | Deliverable | Due Date | Type | Assigned To | Status | Notes |
| :---: | :--- | :---: | :---: | :--- | :---: | :--- |
| 1 | Coordinating with members and adviser for planning / reviewing and documenting panel recommendations | Week 1 | Orientation | All Members | Done | All three panelists' recommendations (Maurat, Ramirez, Isip) and Dr. Salazar's RRL pointers compiled and mapped. |
| 2 | Chapter 1 & 2 Revisions (SOP alignment, research gap, RRL comparison, ACM citations) | Week 2 | Chapter | All Members | Done | Completed Ch. 1–2 revisions (RQ1–RQ5 alignment, single-activity SMART objectives, thematic RRL synthesis, Web3-adapted scarce-data RRL, operational definitions, ACM Author/Date citations). |
| 3 | Chapter 3 Methodology Revisions (Architecture, ML pipeline justification, dataset & feature clarification) | Week 3-4 | Chapter | All Members | Done | Completed Ch. 3 methodology-only revision (scores moved to Ch. 4), operational real-time/dedup/PoC replay specs, 28-vs-26 reconciliation, and leak-free altflex_ml pipeline. |
| 4 | Dataset Expansion, PoC Replay Audit & Full ML Experimentation (Unsupervised + Supervised Benchmarks) | Week 5-6 | Chapter | Talosig / Glodo / Dela Rama | Pending | Run altflex_ml on audited real DeFiHackLabs traces; generate Ch. 4 Group CV, Temporal, LOPO, and ablation tables. |
| 5 | Human Usability Evaluation (SUS Survey & Guided Walkthroughs) & Chapter 4 Results and Discussion | Week 7-8 | Chapter | All Members | Pending | Conduct purposive practitioner (5–8) & end-user (5–8) SUS sessions; write Ch. 4 tables, confusion matrices & descriptive SUS analysis. |
| 6 | Chapter 5 Summary, Conclusions, Recommendations & Complete ACM Reference Verification | Week 9 | Chapter | Dalida / Glodo | Pending | Map Ch. 5 conclusions 1-to-1 to RQ1–RQ5; finalize verified ACM Author/Date bibliography and appendices. |
| 7 | Full Manuscript Integration, Formatting Audit & Adviser Endorsement | Week 10 | Chapter | All Members | Pending | Consolidate Chapters 1–5 DOCX, verify bolding/table readability/citations, and secure Dr. Salazar's defense endorsement. |
| 8 | Thesis 2 Oral Defense Slide Deck, Live System Demo Rehearsal & Mock Q&A | Week 10 | Prep | All Members | Pending | Rehearse end-to-end Next.js + Foundry + altflex_ml demo and panel probing Q&A (Appendix C). |
| 9 | Thesis 2 Final Oral Defense & Post-Defense Compliance Submission | Week 11-13.5 | Defense | All Members | Pending | Final Thesis 2 defense presentation and archival submission. |

## 3. Panel Compliance (40 Consolidated Recommendations)

| # | Recommendation | By | Category | Assigned To | Action Taken / Location in Manuscript | Status |
| :---: | :--- | :---: | :---: | :--- | :--- | :---: |
| 1 | Rewrite the Statement of the Problem as research questions aligned with the objectives; it currently repeats the Background. | Maurat | Docs | Dalida / Talosig | Ch. 1.2 (Chapter_1_Introduction.md) — Rewritten into RQ1–RQ5 aligned 1-to-1 with Objectives 1–5. | For Reviewing |
| 2 | Keep Chapter 3 focused on methodology. Move reported scores and findings to the later Results and Discussion chapter. | Maurat | Docs | Glodo / Talosig | Ch. 3 purged of all scores/plots; Thesis 1 baseline relocated cleanly to Ch. 4.1 (Chapter_4_and_5_Scaffolds.md). | For Reviewing |
| 3 | Clarify the planned ML evaluation—data splits, threshold selection, metrics, and checks for duplicate or related incidents—before reporting results. | Maurat | Prototype | Talosig / Glodo | Ch. 3.6–3.8 & altflex_ml — Documented IncidentProtocolGroupKFold, Temporal/LOPO splits, OOF threshold tuning, and PR-AUC/ROC-AUC/MCC/Hamming metrics. | For Reviewing |
| 4 | Explain the dataset and labels: how the 120 samples will be selected and labeled, the number per category, and how labels will be verified. | Maurat | Prototype | Glodo / Dela Rama | Ch. 3.4 (Table 3.2) & Appendix C — Exact per-class counts (32..10, 195 assignments), inclusion rules, and dual-reviewer + trace verification. | For Reviewing |
| 5 | Narrow claims in Chapters 1–3. Define what 'real-time' means or describe the platform as periodically updated; avoid unsupported claims about early warning, attack prevention, or uniqueness. | Maurat | Docs | Dalida / Buno | Ch. 1.1, 1.4, 1.5 & Ch. 3.3.1 — Defined periodic BullMQ polling + async replay; removed early-warning/prevention/uniqueness claims. | For Reviewing |
| 6 | Align the scope: Correct the attack-category and blockchain counts, and use consistent supported-chain lists. | Maurat | Docs | Buno / Dalida | Ch. 1.5 (Tables 1.1 & 1.2) — Fixed 15 DB vectors vs. 10 ML patterns and 10+ ETL chains vs. 5 EVM replay chains. | For Reviewing |
| 7 | Justify deduplication: Explain the matching key and preserve source details; use transaction hashes or canonical IDs when available. | Maurat | Docs | Buno / Dela Rama | Ch. 3.3.2 — Formalized composite key (protocol + UTC date + chain) + tx_hash/canonical ID matching and preserved raw URLs/JSONB. | For Reviewing |
| 8 | Clarify exploit replay: Document each PoC's source, fork block, RPC needs, and limits, and explain how it maps to an incident. | Maurat | Docs | Dela Rama / Buno | Ch. 3.3.3 & Appendix A — Documented Foundry fork_block (block - 1), archive RPC needs, 60s timeout, and Appendix A PoC Registry. | For Reviewing |
| 9 | Fix feature-processing inconsistencies: Remove the unsuitable 'gradient saturation' rationale for XGBoost and reconcile the 28-feature and 26-feature descriptions. | Maurat | Prototype | Glodo / Talosig | Ch. 3.5 (Table 3.3) & altflex_ml — Removed gradient-saturation claim; tied log1p+RobustScaler to clustering/outliers; reconciled 28/26/25. | For Reviewing |
| 10 | Specify human evaluation: Define evaluator qualifications, tasks, survey items, and scoring; limit conclusions to descriptive feedback. | Maurat | Prototype | Glodo / All Members | Ch. 3.10 & Appendix B — Specified qualifications, 5 walkthrough tasks, 10-item SUS + 5-item data items, formula, and descriptive limits. | In Progress |
| 11 | Check references: Resolve duplicate entries and citation mismatches; verify claims against their sources. | Maurat | Docs | Dalida / Glodo | References_ACM_Author_Date.md — Removed 3 duplicate entries, fixed wrong arXiv authors/titles, verified dates/DOIs, removed dead URLs. | For Reviewing |
| 12 | Change the format to ACM, Author/Date style. | Ramirez | Docs | Dalida / Glodo | All chapters & References_ACM_Author_Date.md converted uniformly to ACM Author/Date format. | For Reviewing |
| 13 | Apply bold formatting only to headings, subheadings, or key terms where necessary and maintain a consistent style throughout the document. | Ramirez | Docs | Dalida / Glodo | Cleaned bold formatting across revised Ch. 1–3 and export_to_docx.py template. | For Reviewing |
| 14 | Rewrite Statement of the Problem to eliminate verbatim repetition of Background and add specific research questions. | Ramirez | Docs | Dalida / Talosig | Ch. 1.2 rewritten into concise problem statement + five distinct Research Questions (RQ1–RQ5). | For Reviewing |
| 15 | Simplify Objective number two (currently too detailed). | Ramirez | Docs | Dalida | Ch. 1.3 Objective 2 simplified to single-activity scheduled ETL ingestion and deduplication. | For Reviewing |
| 16 | Split/streamline Objectives 2, 3, and 4 so each contains a single primary activity. | Ramirez | Docs | Dalida / Talosig | Ch. 1.3 Objectives 1–5 each scoped to one clear SMART engineering/evaluation activity. | For Reviewing |
| 17 | Justify why 0.80 was selected as the performance threshold. | Ramirez | Docs | Talosig / Glodo | Ch. 1.3 — Added dedicated justification for >= 0.80 Macro F1-score enforcing rare-class parity. | For Reviewing |
| 18 | Add evaluation criteria in Objective 5 (accuracy, precision, recall, F1 score, confusion matrix, ROC-AUC). | Ramirez | Prototype | Talosig / Glodo | Ch. 1.3 Objective 5 & Ch. 3.8 — Added accuracy, macro P/R/F1, confusion matrices, ROC-AUC, PR-AUC, MCC, Hamming loss, and SUS. | For Reviewing |
| 19 | Synthesize findings across previous studies rather than merely describing individual studies. | Ramirez | Docs | Dalida / Glodo | Ch. 2.1 restructured into cross-study thematic synthesis comparing findings and limitations. | For Reviewing |
| 20 | Explicitly state which specific limitation among all reviewed platforms motivated ALTFLEX. | Ramirez | Docs | Dalida / Buno | Ch. 2.2.2 — Articulated three-way fragmentation and single explicit motivating limitation uniting ETL + replay + ML. | For Reviewing |
| 21 | Justify the 120-sample dataset. | Ramirez | Docs | Glodo / Dela Rama | Ch. 3.4.2 — Justified 120 verified reproducible DeFiHackLabs PoCs vs. artificial suites + Thesis 2 expansion plan. | For Reviewing |
| 22 | Discuss results in Chapter 4, not in Chapter 3 (Chapter 3 should describe the process, not outcomes). | Ramirez | Docs | Glodo / Talosig | All scores, convergence tables, and Grafana outputs moved out of Ch. 3 into Chapter_4_and_5_Scaffolds.md. | For Reviewing |
| 23 | Address whether the model trained on 120 incidents performs well on future unseen exploits. | Ramirez | Prototype | Talosig | Ch. 3.6–3.7 & altflex_ml — Added Temporal Holdout, LOPO validation, and Isolation Forest novelty scoring; live CSV Ch. 4 run pending. | In Progress |
| 24 | Provide stronger comparative analysis benchmarking XGBoost against alternative ML algorithms and ALTFLEX against existing platforms. | Ramirez | Prototype | Talosig / Buno | Ch. 2.2.3, Ch. 4 & altflex_ml — Implemented 7-model ML benchmark + 5 clustering baselines + platform capability matrix; live CSV Ch. 4 run pending. | In Progress |
| 25 | Follow the prescribed manuscript format consistently. | Isip | Docs | Dalida / Glodo | Uniform markdown & DOCX template applied across Chapters 1–3, references, and appendices. | For Reviewing |
| 26 | Improve the readability of tables, figures, and images. | Isip | Docs | Dalida / Glodo | Replaced dense multi-page blocks with focused structured tables and Mermaid workflow diagrams. | For Reviewing |
| 27 | Use operational definitions for technical terms as applied in the study, arranged alphabetically. | Isip | Docs | Dalida / Glodo | Ch. 1.6 rewritten with 25 alphabetically ordered operational definitions tied directly to ALTFLEX. | For Reviewing |
| 28 | Ensure proper ACM citation and referencing format. | Isip | Docs | Dalida / Glodo | 100% of prose and bibliography entries standardized to verified ACM Author/Date style. | For Reviewing |
| 29 | Review the manuscript for grammatical errors, typographical errors, and repetitive discussions. | Isip | Docs | Dalida / Glodo | Eliminated duplicate narratives and fixed typos/historical exploit dates (Euler 2023, Nomad 2022, Curve 2023, Ronin 2022). | For Reviewing |
| 30 | Revise the Statement of the Problem and ensure research objectives are aligned with proposed system features. | Isip | Docs | Dalida / Talosig | Ch. 1.2–1.3 aligned 1-to-1 across RQ1–RQ5, Objectives 1–5, and system modules. | For Reviewing |
| 31 | Strengthen the discussion of related literature by providing a clearer comparison of existing studies and systems. | Isip | Docs | Dalida / Glodo | Ch. 2.1–2.2 expanded with comparative Table 2.1 and adapted scarce-data RRL (Chale & Bastian 2022; Zouhri & Idri 2024; Wolf et al. 2024; Engelen et al. 2021). | For Reviewing |
| 32 | Clearly establish the research gap and the specific contribution of ALTFLEX. | Isip | Docs | Dalida / Buno | Ch. 2.2.2 defines the exact three-way integration gap addressed by ALTFLEX. | For Reviewing |
| 33 | Clarify the meaning of 'real-time' processing and specify the actual data refresh and processing time. | Isip | Docs | Buno | Ch. 1.5 & Ch. 3.3.1 specify hourly DefiLlama cron, 6-hour DeFiHackLabs cron, and 60s async Foundry RPC timeout. | For Reviewing |
| 34 | Identify the blockchain networks supported by each system component, particularly the ETL, forensic simulation, and ML modules. | Isip | Prototype | Buno / Dela Rama | Ch. 1.5 Table 1.1 separates 10+ ETL networks from 5 archive EVM networks (Ethereum, BNB Chain, Polygon, Arbitrum, Base). | For Reviewing |
| 35 | Provide a clear explanation and mapping of the 15 Attack Vector categories and the 10 ML Exploit Pattern classes. | Isip | Prototype | Buno / Glodo | Ch. 1.5 Table 1.2 maps all 15 DB categories vs. 10 ML patterns and documents why 5 off-chain/revert categories are excluded. | For Reviewing |
| 36 | Justify the use of 120 exploit incidents and provide the distribution of samples per classification category. | Isip | Docs | Glodo / Dela Rama | Ch. 3.4.2 & Table 3.2 provide selection criteria and exact per-class support counts (32 down to 10). | For Reviewing |
| 37 | Clarify the inconsistency between the 28 extracted features and the 26 structural features used by the ML model. | Isip | Docs | Glodo / Talosig | Ch. 3.5 Table 3.3 reconciles 28 extracted = 25 pure structural + 1 pre_audit_status + 2 suppressed volatile fields. | For Reviewing |
| 38 | Provide appropriate measures to prevent data leakage. | Isip | Prototype | Talosig | Ch. 3.7 & test_leakage_audit.py implement Group K-Fold, temporal/LOPO splits, fold-internal scaling/unsupervised fitting, and OOF tuning. | For Reviewing |
| 39 | Further justify the reported high ML performance and the selected classification threshold. | Isip | Docs | Talosig / Glodo | Ch. 3.6–3.8 & Ch. 4 replace single-threshold claims with OOF calibration, PR-AUC, ROC-AUC, MCC, Hamming loss, and Brier score. | For Reviewing |
| 40 | Present a clear end-to-end workflow showing how data collection, processing, forensic simulation, feature extraction, ML classification, and dashboard visualization are integrated. | Isip | Docs | Buno / Talosig | Ch. 3.9 Figure 3.1 presents the unified end-to-end Mermaid architecture and data-flow diagram. | For Reviewing |

## 4. Consultation Logs

| # | Consultation Log | Due Date | SPR | Chapter Due | Agenda / Topics | Adviser Feedback / Action Items | Log | SPR |
| :---: | :--- | :---: | :---: | :---: | :--- | :--- | :---: | :---: |
| 1 | Consultation Log 1 | 2026-11-16 | SPR 1 | Chp. 1 | Chapter 1 revision, review of panel recommendations, and compliance.                                              Focus: statement of the problem, research questions, objectives alignment, and research gap. | Compile and review the document, panel recommendations, and final manuscript. Reconsult once all documents are presented. Action items: revise Chapter 1, align research questions with objectives, and prepare a compliance list of panel recommendations. | Done | Done |
| 2 | Consultation Log 2 | 2026-12-02 | SPR 2 | Chp.1,2,3 | Submitted and reviewed the revised Chapters 1 to 3 manuscript alongside panel remarks from Prof. Ramirez and Prof. Isip, clarifying system boundaries and addressing Chapter 3 machine learning concerns regarding overfitting, data leakage, feature count discrepancies, and perfect classification metrics. | Address ML overfitting and perfect-metric bias as part of the study's novelty by benchmarking additional classifiers alongside XGBoost, enforcing leak-free cross-validation preprocessing, resolving remaining Chapter 1 to 3 panel revisions, and submitting the consolidated compliance to-do list. | Done | Done |
| 3 | Consultation Log 3 | 2026-12-19 | SPR 3 | Ch. 1–3 Final | Verify consolidated Ch. 1–3 major revisions (docs/revised-manuscript/ALTFLEX_Thesis2_Revised_Chapters_1_to_3.docx: ACM Author/Date format, RQ1–RQ5, Web3-adapted scarce-data RRL, 28-vs-26 features, operational definitions), 40-item Panel Compliance matrix, and leak-free ml-engineering/altflex_ml/ + ALTFLEX_Thesis2_ML_Pipeline.ipynb (7/7 leakage tests passing). | Review revised Chapters 1–3 DOCX, confirm all 37/40 'For Reviewing' compliance items, and approve transition to live DeFiHackLabs CSV Ch. 4 empirical benchmarking and practitioner SUS sessions. | Not started | Not started |
| 4 | Consultation Log 4 | 2027-01-08 | SPR 4 | Ch. 4 (ML) | Audit expanded DeFiHackLabs real trace CSV, Appendix A PoC replay registry, and full Stage 1 (GMM/HDBSCAN/IsoForest) + Stage 2 (7-model) benchmark outputs. | Validate Group CV, Temporal Holdout, LOPO, and 25/26/28 feature ablation metrics for Chapter 4. | Not started | Not started |
| 5 | Consultation Log 5 | 2027-01-22 | SPR 5 | Ch. 4 (SUS) | Review practitioner (n=5–8) and target end-user (n=5–8) SUS walkthrough sessions and descriptive usability/data-completeness findings. | Finalize Chapter 4 Results and Discussion (ML benchmarks, platform capability comparison, and descriptive SUS evaluation). | Not started | Not started |
| 6 | Consultation Log 6 | 2027-02-05 | SPR 6 | Ch. 5 | Review Chapter 5 Summary, Conclusions, and Recommendations mapped 1-to-1 to RQ1–RQ5. | Ensure conclusions strictly match empirical Chapter 4 evidence without overclaiming. | Not started | Not started |
| 7 | Consultation Log 7 | 2027-02-12 | SPR 7 | Full Draft | End-to-end manuscript audit: ACM citations, table/figure readability, bolding consistency, and Panel Compliance sign-off check. | Resolve any remaining adviser formatting or editorial remarks. | Not started | Not started |
| 8 | Consultation Log 8 | 2027-02-19 | SPR 8 | Mock Defense | Thesis 2 defense slide walkthrough, live Next.js + Foundry + altflex_ml demonstration check, and mock Q&A. | Refine defense responses to Maurat's, Ramirez's, and Isip's technical rubrics. | Not started | Not started |
| 9 | Consultation Log 9 | 2027-02-26 | SPR 9 | Final Defense | Final pre-defense readiness clearance and post-defense archival checklist. | Secure adviser endorsement and submit final Thesis 2 deliverables. | Not started | Not started |
