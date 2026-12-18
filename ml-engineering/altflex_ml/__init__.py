"""ALTFLEX Thesis 2 Hybrid Unsupervised + Supervised Multi-Label ML Package."""

from .metrics import (
    compute_multilabel_metrics,
    compute_unsupervised_metrics,
    per_class_confusion_table,
)
from .preprocessing import (
    EVMFeaturePreprocessor,
    MinorityTabularAugmenter,
    collinearity_report,
    synthetic_fidelity_report,
)
from .schema import (
    ATTACK_VECTORS_15,
    CHAIN_EVM_REPLAY_5,
    CHAINS_ETL_10_PLUS,
    EXCLUDED_OFFCHAIN_REVERT_5,
    EXPLOIT_PATTERNS_10,
    EXTRACTED_FEATURES_28,
    NON_VOLATILE_FEATURES_26,
    PROTOCOL_METADATA_1,
    STRUCTURAL_FEATURES_25,
    VOLATILE_METADATA_2,
    DatasetAuditReport,
    audit_exploit_dataset,
    generate_dry_run_dataset,
)
from .splits import (
    IncidentProtocolGroupKFold,
    LeaveOneProtocolGroupOut,
    TemporalHoldoutSplit,
)
from .supervised import (
    HeuristicExploitBaseline,
    HybridUnsupervisedXGBoost,
    run_supervised_benchmark,
)
from .unsupervised import (
    UnsupervisedExploitSuite,
    UnsupervisedFeatureAugmenter,
    mine_cooccurrence_rules,
)

__all__ = [
    "ATTACK_VECTORS_15",
    "CHAINS_ETL_10_PLUS",
    "CHAIN_EVM_REPLAY_5",
    "EXCLUDED_OFFCHAIN_REVERT_5",
    "EXPLOIT_PATTERNS_10",
    "EXTRACTED_FEATURES_28",
    "NON_VOLATILE_FEATURES_26",
    "PROTOCOL_METADATA_1",
    "STRUCTURAL_FEATURES_25",
    "VOLATILE_METADATA_2",
    "DatasetAuditReport",
    "EVMFeaturePreprocessor",
    "HeuristicExploitBaseline",
    "HybridUnsupervisedXGBoost",
    "IncidentProtocolGroupKFold",
    "LeaveOneProtocolGroupOut",
    "MinorityTabularAugmenter",
    "TemporalHoldoutSplit",
    "UnsupervisedExploitSuite",
    "UnsupervisedFeatureAugmenter",
    "audit_exploit_dataset",
    "collinearity_report",
    "compute_multilabel_metrics",
    "compute_unsupervised_metrics",
    "generate_dry_run_dataset",
    "mine_cooccurrence_rules",
    "per_class_confusion_table",
    "run_supervised_benchmark",
    "synthetic_fidelity_report",
]
