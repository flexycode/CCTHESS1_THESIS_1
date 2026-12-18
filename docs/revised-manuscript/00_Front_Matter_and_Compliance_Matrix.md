# ALTFLEX: A REAL-TIME MULTI-CHAIN WEB3 EXPLOIT INTELLIGENCE PLATFORM

**A Thesis**  
Presented to the Faculty of Computer Science  
College of Computing and Information Technologies  
National University – Manila  

In Partial Fulfillment of the Requirements for the Degree  
Bachelor of Science in Computer Science with Specialization in Machine Learning and Digital Forensics  

**BY**  
Buno, Anthonee Kriel S. (BSCS – DF)  
Dalida, Nicko Nehcterg M. (BSCS – DF)  
Dela Rama, Rinoah Venedict B. (BSCS – DF)  
Glodo, Jannah Cleine T. (BSCS – ML)  
Talosig, Jay Arre P. (BSCS – ML)  

**Dr. Armida P. Salazar**  
Thesis Adviser  

**Oral Defense Panel**  
Prof. Elizeo Q. Ramirez (Panel Chair)  
Prof. Elsie V. Isip (Panel Member)  
Prof. John Ivan C. Maurat (Panel Member)  

Thesis 1 Defense: October 5, 2026 (Passed with Major Revisions)  
Thesis 2 Revised Submission: Academic Year 2026–2027  

---

## Table of Contents

- Front Matter and Master Panel Compliance Matrix (`00_Front_Matter_and_Compliance_Matrix.md`)
- Chapter 1: Introduction (`Chapter_1_Introduction.md`)
  - 1.1 Background of the Study
  - 1.2 Statement of the Problem
  - 1.3 Objectives of the Study
  - 1.4 Significance of the Study
  - 1.5 Scope and Delimitations
  - 1.6 Definition of Terms
- Chapter 2: Review of Related Literature and Studies (`Chapter_2_Review_of_Related_Literature.md`)
  - 2.1 Thematic Review of Related Literature and Studies
  - 2.2 Synthesis and Research Gap Analysis
  - 2.3 Theoretical Framework
  - 2.4 Conceptual Framework
- Chapter 3: Research Design and Methodology (`Chapter_3_Research_Design_and_Methodology.md`)
  - 3.1 Research Design
  - 3.2 Research Environment
  - 3.3 Operational Data Engineering and Forensic Replay Procedures
  - 3.4 Dataset Curation, Labeling, Justification, and Expansion Protocol
  - 3.5 Feature Engineering and 28-vs-26 Feature Reconciliation
  - 3.6 Machine Learning Architecture (Hybrid Unsupervised and Supervised Pipeline)
  - 3.7 Data Leakage Prevention and Generalization Validation Design
  - 3.8 Evaluation Metrics Protocol
  - 3.9 System Prototype Architecture and End-to-End Integrated Workflow
  - 3.10 Human Evaluation Protocol and Ethical Considerations
- Chapters 4 and 5: Results, Discussion, Conclusions, and Recommendations Scaffolds (`Chapter_4_and_5_Scaffolds.md`)
- References (ACM Author/Date Style) (`References_ACM_Author_Date.md`)
- Appendices (`Appendix_PoC_Replay_and_SUS_Instrument.md`)
  - Appendix A: Reproducible Foundry PoC Replay Registry Schema and Starter Table
  - Appendix B: System Usability Scale (SUS) and Data Quality Evaluation Instrument
  - Appendix C: Direct Responses to Oral Defense Probing Questions

---

## Master Panelist & Adviser Compliance Matrix

| ID | Reviewer | Directive / Recommendation | Resolution in Thesis 2 Revision | Target Location |
| :--- | :--- | :--- | :--- | :--- |
| **I-01** | Prof. Isip | Follow prescribed manuscript format consistently | Standardized chapter/section hierarchy, uniform markdown-to-DOCX styling, consistent table/figure numbering | All files in `docs/revised-manuscript/` |
| **I-02** | Prof. Isip | Improve readability of tables, figures, and images | Replaced cramped multi-page tables with concise structured tables and clear Mermaid diagrams | Chapters 1, 2, 3 |
| **I-03** | Prof. Isip | Use operational definitions for technical terms as applied in the study, arranged alphabetically | Rewrote Section 1.6 in strict alphabetical order defining each term by its operational role in ALTFLEX | `Chapter_1_Introduction.md` (Section 1.6) |
| **I-04** | Prof. Isip | Ensure proper ACM citation and referencing format | Converted 100% of in-text citations and bibliography entries to ACM Author/Date format; fixed wrong author/arXiv mappings | All chapters & `References_ACM_Author_Date.md` |
| **I-05** | Prof. Isip | Review manuscript for grammatical errors, typographical errors, and repetitive discussions | Removed duplicate paragraphs across Ch. 1–3, corrected typographical and grammar errors, and fixed historical exploit dates | Chapters 1, 2, 3 |
| **I-06** | Prof. Isip | Revise Statement of the Problem and align research objectives with system features | Replaced copied background narrative with five explicit Research Questions (RQ1–RQ5) mapped 1-to-1 to Objectives 1–5 | `Chapter_1_Introduction.md` (Sections 1.2–1.3) |
| **I-07** | Prof. Isip | Strengthen RRL by providing a clearer comparison of existing studies and systems | Added thematic comparison and structured Table 2.1 Comparative Platform & Literature Gap Matrix | `Chapter_2_Review_of_Related_Literature.md` (Sections 2.1–2.2) |
| **I-08** | Prof. Isip | Clearly establish the research gap and specific contribution of ALTFLEX | Articulated the exact three-way structural fragmentation and specific architectural gap motivating ALTFLEX | `Chapter_2_Review_of_Related_Literature.md` (Section 2.2.2) |
| **I-09** | Prof. Isip | Clarify meaning of "real-time" processing and specify actual data refresh/processing time | Defined "real-time" operationally as scheduled BullMQ cron polling (hourly DefiLlama / 6-hour DeFiHackLabs) plus asynchronous on-demand replay (60 s RPC timeout) | `Chapter_1_Introduction.md` (1.5) & `Chapter_3` (3.3.1) |
| **I-10** | Prof. Isip | Identify blockchain networks supported by each system component (ETL, simulation, ML) | Separated Engine α (10+ chains) from Engine β & ML (5 EVM archive-accessible chains: Ethereum, BNB Chain, Polygon, Arbitrum, Base) | `Chapter_1_Introduction.md` (Table 1.1) & `Chapter_3` (3.2) |
| **I-11** | Prof. Isip | Provide clear explanation and mapping of 15 Attack Vector categories and 10 ML Exploit Pattern classes | Added explicit mapping table separating 15 DB Attack Vectors from 10 EVM-trace ML Exploit Patterns and explaining the 5 excluded categories | `Chapter_1_Introduction.md` (Table 1.2) |
| **I-12** | Prof. Isip | Justify use of 120 exploit incidents and provide distribution per classification category | Documented empirical PoC selection rationale and exact per-class support table (195 label assignments across 120 incidents; mean cardinality 1.625) | `Chapter_3_Research_Design_and_Methodology.md` (Section 3.4) |
| **I-13** | Prof. Isip | Clarify inconsistency between 28 extracted features and 26 structural features | Reconciled 28 extracted = 25 pure structural trace features + 1 `pre_audit_status` contextual field + 2 dropped volatile fields (`loss_amount_log`, `chain_id`), with planned 25/26/28 ablation | `Chapter_3_Research_Design_and_Methodology.md` (Section 3.5) |
| **I-14** | Prof. Isip | Provide appropriate measures to prevent data leakage | Implemented & documented incident/protocol Group K-Fold, temporal holdout, LOPO, fold-internal scaling/unsupervised fitting, OOF threshold tuning, and automated unit tests | `Chapter_3` (Section 3.7) & `ml-engineering/altflex_ml/tests/test_leakage_audit.py` |
| **I-15** | Prof. Isip | Further justify reported high ML performance and selected classification threshold | Relocated Thesis 1 scores out of Ch. 3; replaced single-threshold reporting with PR-AUC, ROC-AUC, MCC, Hamming Loss, Brier Score, and fold-internal OOF threshold calibration | `Chapter_3` (3.6–3.8) & `Chapter_4_and_5_Scaffolds.md` |
| **I-16** | Prof. Isip | Present a clear end-to-end workflow across collection, processing, simulation, feature extraction, ML, and dashboard | Added integrated end-to-end Mermaid architecture & workflow diagram linking all six stages | `Chapter_3_Research_Design_and_Methodology.md` (Section 3.9) |
| **M-01** | Prof. Maurat | Rewrite SOP as research questions aligned with objectives | Rewrote Section 1.2 into RQ1–RQ5 aligned 1-to-1 with Objectives 1–5 | `Chapter_1_Introduction.md` (Section 1.2) |
| **M-02** | Prof. Maurat | Keep Chapter 3 focused on methodology; move reported scores to Chapter 4 | Purged all Thesis 1 metrics, convergence plots, and Grafana scores from Ch. 3 and relocated them cleanly to Ch. 4 baseline section | `Chapter_3` & `Chapter_4_and_5_Scaffolds.md` |
| **M-03** | Prof. Maurat | Clarify planned ML evaluation (splits, threshold selection, metrics, duplicate checks) before results | Documented `IncidentProtocolGroupKFold`, temporal & LOPO splits, OOF calibration, multi-metric suite, and deduplication checks | `Chapter_3_Research_Design_and_Methodology.md` (3.6–3.8) |
| **M-04** | Prof. Maurat | Explain dataset and labels: selection, per-category counts, verification | Documented selection criteria, exact per-class support table, and dual-reviewer + cross-source provenance verification | `Chapter_3_Research_Design_and_Methodology.md` (Section 3.4) |
| **M-05** | Prof. Maurat | Narrow claims in Chapters 1–3; remove unsupported early-warning, attack-prevention, and uniqueness claims | Reframed platform strictly as a periodically updated post-incident intelligence and forensic pattern-analysis tool | `Chapter_1_Introduction.md` (1.1, 1.4, 1.5) |
| **M-06** | Prof. Maurat | Align scope: correct attack-category and blockchain counts; consistent chain lists | Fixed Attack Vector list numbering (15, not 16), reconciled 10+ ETL chains vs. 5 EVM replay chains | `Chapter_1_Introduction.md` (1.5 & 1.6) |
| **M-07** | Prof. Maurat | Justify deduplication: matching key, preserve source details, use tx hashes/canonical IDs | Formalized composite key (`protocolName + incidentDate + chainId`) + primary `tx_hash` + canonical source IDs + preserved raw URLs | `Chapter_3_Research_Design_and_Methodology.md` (Section 3.3.2) |
| **M-08** | Prof. Maurat | Clarify exploit replay: PoC source, fork block, RPC needs, limits, incident mapping | Documented Foundry fork-block (`block - 1`), archive RPC specs, execution limits, and Appendix A PoC Registry | `Chapter_3` (3.3.3) & `Appendix_PoC_Replay_and_SUS_Instrument.md` |
| **M-09** | Prof. Maurat | Fix feature-processing inconsistencies: remove unsuitable tree-scaling rationale for XGBoost; reconcile 28 vs. 26 | Removed unsuitable neural-saturation claim; anchored `log1p + RobustScaler` to distance-based unsupervised models and outlier consistency; reconciled 28/26/25 | `Chapter_3_Research_Design_and_Methodology.md` (Section 3.5) |
| **M-10** | Prof. Maurat | Specify human evaluation: evaluator qualifications, tasks, survey items, scoring, descriptive scope | Defined practitioner/user eligibility, 5 walkthrough tasks, 10-item SUS + 5-item data quality survey, SUS formula, descriptive-only limits | `Chapter_3` (3.10) & `Appendix_PoC_Replay_and_SUS_Instrument.md` |
| **M-11** | Prof. Maurat | Check references: resolve duplicates and mismatches; verify claims against sources | Deduplicated Chaliasos et al. (2024), De Baets et al. (2024), and Wu et al. (2021); corrected arXiv author/title mismatches; removed pirated/dead links | `References_ACM_Author_Date.md` |
| **R-01** | Prof. Ramirez | Change format to ACM Author/Date style | Applied ACM Author/Date in-text citations and reference list consistently | All files in `docs/revised-manuscript/` |
| **R-02** | Prof. Ramirez | Apply bold formatting strictly to headings, subheadings, or key terms | Removed non-heading narrative bolding across prose | All files in `docs/revised-manuscript/` |
| **R-03** | Prof. Ramirez | Rewrite SOP to eliminate verbatim repetition and add specific research questions | Replaced duplicated narrative with concise framing + RQ1–RQ5 | `Chapter_1_Introduction.md` (Section 1.2) |
| **R-04** | Prof. Ramirez | Simplify Objective 2 | Streamlined Objective 2 to single-activity ETL ingestion and deduplication | `Chapter_1_Introduction.md` (Section 1.3) |
| **R-05** | Prof. Ramirez | Split/streamline multi-activity Objectives 2, 3, and 4 | Scoped Objectives 1–5 to one primary engineering/evaluation activity each | `Chapter_1_Introduction.md` (Section 1.3) |
| **R-06** | Prof. Ramirez | Justify why 0.80 was selected as the performance threshold | Added dedicated subsection justifying Macro F1 >= 0.80 for rare-class parity | `Chapter_1_Introduction.md` (Section 1.3) |
| **R-07** | Prof. Ramirez | Add classification metrics (accuracy, precision, recall, F1, confusion matrix, ROC-AUC) to Objective 5 | Expanded Objective 5 with full classification, ranking, and SUS criteria | `Chapter_1_Introduction.md` (Section 1.3) |
| **R-08** | Prof. Ramirez | Synthesize previous studies rather than merely describing them | Rewrote Chapter 2 into thematic synthesis with cross-study comparisons | `Chapter_2_Review_of_Related_Literature.md` (Section 2.1) |
| **R-09** | Prof. Ramirez | Explicitly state the specific limitation motivating ALTFLEX | Highlighted the three-way structural fragmentation and single motivating gap | `Chapter_2_Review_of_Related_Literature.md` (Section 2.2.2) |
| **R-10** | Prof. Ramirez | Discuss results in Chapter 4, not Chapter 3 | Relocated all empirical scores/tables to Chapter 4 scaffold | `Chapter_3` & `Chapter_4_and_5_Scaffolds.md` |
| **R-11** | Prof. Ramirez | Address generalization to future unseen exploits from 120 incidents | Implemented Temporal Holdout, LOPO validation, and Isolation Forest novelty scoring | `Chapter_3` (3.6–3.7) & `ml-engineering/altflex_ml/` |
| **R-12** | Prof. Ramirez | Strengthen comparative benchmarking against alternative ML algorithms and existing platforms | Implemented 7-model ML benchmark + 5-algorithm unsupervised suite + 2D platform benchmarking framework | `Chapter_2` (2.2.3), `Chapter_4` & `ml-engineering/altflex_ml/` |
| **S-01** | Dr. Salazar | Adapt scarce-data RRL (`Chalé & Bastian 2022; Zouhri & Idri 2024; Wolf et al. 2024; Engelen et al. 2021`) to Web3 EVM traces; remove off-domain framing | Integrated all four methodological citations into Section 2.1.4 and Ch. 3 strictly within EVM trace analysis; excluded off-domain file-storage and network-intrusion framing | `Chapter_2` (Section 2.1.4) & `Chapter_3` (Sections 3.4, 3.6) |
| **S-02** | Dr. Salazar (Log #2) | Address ML overfitting/perfect-metric bias as study novelty via multi-model benchmarking & leak-free CV | Built Hybrid Unsupervised + Supervised pipeline with Group CV, Temporal Holdout, LOPO, and multi-metric evaluation | `ml-engineering/altflex_ml/` & `Chapter_3` |
