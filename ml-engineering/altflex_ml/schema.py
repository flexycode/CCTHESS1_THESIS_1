"""Canonical ALTFLEX domain schema, label-provenance auditing, and dry-run generator."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd

# Engine alpha (ETL & Dashboard) supported chains (10+)
CHAINS_ETL_10_PLUS: Tuple[str, ...] = (
    "Ethereum",
    "BNB Chain",
    "Polygon",
    "Arbitrum",
    "Solana",
    "Avalanche",
    "Fantom",
    "Base",
    "Optimism",
    "Gnosis",
)

# Engine beta (Forensic Simulation & ML) strictly delimited to 5 EVM chains
CHAIN_EVM_REPLAY_5: Tuple[str, ...] = (
    "Ethereum",
    "BNB Chain",
    "Polygon",
    "Arbitrum",
    "Base",
)

# 15 standardized database Attack Vector categories
ATTACK_VECTORS_15: Tuple[str, ...] = (
    "Access Control",
    "Flash Loan",
    "Oracle Manipulation",
    "Reentrancy",
    "Phishing",
    "Rug Pull",
    "Front-Running",
    "DAO Governance",
    "Arithmetic Overflow",
    "Delegatecall Injection",
    "Denial of Service",
    "Replay Attack",
    "Self-Destruct",
    "Bridge Exploit",
    "Logic Error",
)

# 5 categories retained in DB/Dashboard but excluded from single-tx EVM ML scope
EXCLUDED_OFFCHAIN_REVERT_5: Tuple[str, ...] = (
    "Phishing",
    "Rug Pull",
    "DAO Governance",
    "Replay Attack",
    "Denial of Service",
)

# 10 on-chain Exploit Pattern ML classes (exact canonical order)
EXPLOIT_PATTERNS_10: Tuple[str, ...] = (
    "Flash Loan",
    "Reentrancy",
    "Oracle Manipulation",
    "Access Control",
    "Arithmetic Overflow",
    "Front-Running",
    "Delegatecall Injection",
    "Self-Destruct",
    "Logic Error",
    "Bridge Exploit",
)

# Exact 120-incident baseline positive counts derived from scale_pos_weight = (120 - N_pos) / N_pos
BASELINE_120_CLASS_COUNTS: Dict[str, int] = {
    "Flash Loan": 32,
    "Reentrancy": 17,
    "Oracle Manipulation": 26,
    "Access Control": 25,
    "Arithmetic Overflow": 15,
    "Front-Running": 14,
    "Delegatecall Injection": 10,
    "Self-Destruct": 12,
    "Logic Error": 29,
    "Bridge Exploit": 15,
}

# 25 pure structural EVM execution-trace features (verified from Figure 4)
STRUCTURAL_FEATURES_25: Tuple[str, ...] = (
    "unique_addresses_called",
    "delegatecall_count",
    "storage_slots_mutated",
    "sstore_count",
    "selfdestruct_count",
    "has_price_oracle_before_swap",
    "total_gas_used",
    "recursive_call_detected",
    "total_internal_txns",
    "sload_count",
    "flash_loan_sig_count",
    "admin_sig_count",
    "has_large_borrow_repay",
    "oracle_read_sig_count",
    "reverted_calls_count",
    "gas_per_internal_txn",
    "swap_sig_count",
    "call_value_total",
    "recursive_call_depth",
    "create_create2_count",
    "transfer_count",
    "balance_change_magnitude",
    "cross_contract_call_ratio",
    "max_call_depth",
    "approval_count",
)

# 1 non-volatile contextual protocol metadata feature -> forms 26 features
PROTOCOL_METADATA_1: Tuple[str, ...] = ("pre_audit_status",)

# 2 volatile metadata features suppressed prior to ML fitting -> forms 28 extracted features
VOLATILE_METADATA_2: Tuple[str, ...] = ("loss_amount_log", "chain_id")

NON_VOLATILE_FEATURES_26: Tuple[str, ...] = STRUCTURAL_FEATURES_25 + PROTOCOL_METADATA_1
EXTRACTED_FEATURES_28: Tuple[str, ...] = NON_VOLATILE_FEATURES_26 + VOLATILE_METADATA_2

BINARY_FEATURE_COLS: Tuple[str, ...] = (
    "has_price_oracle_before_swap",
    "recursive_call_detected",
    "has_large_borrow_repay",
    "pre_audit_status",
)

CONTINUOUS_OR_COUNT_FEATURES_22: Tuple[str, ...] = tuple(
    c for c in NON_VOLATILE_FEATURES_26 if c not in BINARY_FEATURE_COLS
)

METADATA_ID_COLS: Tuple[str, ...] = (
    "incident_id",
    "protocol_group",
    "incident_date",
    "tx_hash",
    "chain_name",
    "is_synthetic_dry_run",
)


@dataclass
class DatasetAuditReport:
    """Audit summary aligned with Engelen et al. (2021) data-pipeline verification."""

    n_rows: int
    n_unique_incidents: int
    n_unique_tx_hashes: int
    n_unique_protocols: int
    duplicate_incident_ids: int
    duplicate_tx_hashes: int
    missing_values_total: int
    negative_structural_values: int
    zero_label_rows: int
    mean_label_cardinality: float
    class_counts: Dict[str, int]
    chain_distribution: Dict[str, int]
    is_synthetic_dry_run: bool
    warnings: List[str]

    def to_dict(self) -> Dict[str, object]:
        return {
            "n_rows": self.n_rows,
            "n_unique_incidents": self.n_unique_incidents,
            "n_unique_tx_hashes": self.n_unique_tx_hashes,
            "n_unique_protocols": self.n_unique_protocols,
            "duplicate_incident_ids": self.duplicate_incident_ids,
            "duplicate_tx_hashes": self.duplicate_tx_hashes,
            "missing_values_total": self.missing_values_total,
            "negative_structural_values": self.negative_structural_values,
            "zero_label_rows": self.zero_label_rows,
            "mean_label_cardinality": round(self.mean_label_cardinality, 4),
            "class_counts": self.class_counts,
            "chain_distribution": self.chain_distribution,
            "is_synthetic_dry_run": self.is_synthetic_dry_run,
            "warnings": self.warnings,
        }


def audit_exploit_dataset(df: pd.DataFrame) -> DatasetAuditReport:
    """Validate schema, deduplication invariants, label provenance, and class support."""
    required = set(EXTRACTED_FEATURES_28) | set(EXPLOIT_PATTERNS_10) | {
        "incident_id",
        "protocol_group",
        "incident_date",
        "tx_hash",
    }
    missing_cols = sorted(required - set(df.columns))
    if missing_cols:
        raise ValueError(f"Dataset is missing required columns: {missing_cols}")

    warnings: List[str] = []
    n_rows = len(df)
    dup_incidents = int(df["incident_id"].duplicated().sum())
    dup_txs = int(df["tx_hash"].duplicated().sum())
    if dup_incidents > 0:
        warnings.append(f"Detected {dup_incidents} duplicate incident_id rows.")
    if dup_txs > 0:
        warnings.append(f"Detected {dup_txs} duplicate tx_hash rows.")

    feat_df = df[list(EXTRACTED_FEATURES_28)]
    missing_total = int(feat_df.isna().sum().sum())
    neg_structural = int((df[list(STRUCTURAL_FEATURES_25)] < 0).sum().sum())
    if missing_total > 0:
        warnings.append(f"Detected {missing_total} missing feature values.")
    if neg_structural > 0:
        warnings.append(f"Detected {neg_structural} negative structural count/gas values.")

    label_mat = df[list(EXPLOIT_PATTERNS_10)].to_numpy(dtype=int)
    row_sums = label_mat.sum(axis=1)
    zero_labels = int((row_sums == 0).sum())
    if zero_labels > 0:
        warnings.append(f"Detected {zero_labels} rows with zero positive exploit labels.")

    class_counts = {
        col: int(df[col].sum()) for col in EXPLOIT_PATTERNS_10
    }
    for cls, cnt in class_counts.items():
        if cnt < 10:
            warnings.append(f"Scarce class warning: '{cls}' has only {cnt} positive samples.")

    chain_dist = (
        df["chain_name"].value_counts().to_dict()
        if "chain_name" in df.columns
        else {}
    )
    is_dry = bool(df["is_synthetic_dry_run"].any()) if "is_synthetic_dry_run" in df.columns else False
    if is_dry:
        warnings.append(
            "DRY-RUN SYNTHETIC DATA FLAG ACTIVE: Do not report these scores as empirical Thesis 2 findings."
        )

    return DatasetAuditReport(
        n_rows=n_rows,
        n_unique_incidents=int(df["incident_id"].nunique()),
        n_unique_tx_hashes=int(df["tx_hash"].nunique()),
        n_unique_protocols=int(df["protocol_group"].nunique()),
        duplicate_incident_ids=dup_incidents,
        duplicate_tx_hashes=dup_txs,
        missing_values_total=missing_total,
        negative_structural_values=neg_structural,
        zero_label_rows=zero_labels,
        mean_label_cardinality=float(row_sums.mean()) if n_rows else 0.0,
        class_counts=class_counts,
        chain_distribution={str(k): int(v) for k, v in chain_dist.items()},
        is_synthetic_dry_run=is_dry,
        warnings=warnings,
    )


def generate_dry_run_dataset(
    n_samples: int = 120,
    seed: int = 42,
) -> pd.DataFrame:
    """Generate a schema-compliant, explicitly flagged dry-run EVM trace dataset.

    Used strictly for software pipeline verification, unit testing, and dry-run
    smoke tests when raw Foundry trace CSVs are not yet mounted. Preserves the
    exact 120-incident class prevalences and right-skewed EVM feature geometry.
    """
    rng = np.random.default_rng(seed)

    # Construct multi-label matrix preserving exact target prevalence at n=120
    scale = n_samples / 120.0
    target_counts = {
        k: max(3, int(round(v * scale))) for k, v in BASELINE_120_CLASS_COUNTS.items()
    }
    y = np.zeros((n_samples, len(EXPLOIT_PATTERNS_10)), dtype=int)
    cls_idx = {name: i for i, name in enumerate(EXPLOIT_PATTERNS_10)}

    # Assign primary single/co-occurring patterns realistically
    order = rng.permutation(n_samples)
    # Seed each row with at least one label cyclically first so zero_label_rows == 0
    for i, row_i in enumerate(order):
        c = EXPLOIT_PATTERNS_10[i % len(EXPLOIT_PATTERNS_10)]
        y[row_i, cls_idx[c]] = 1

    for c, target in target_counts.items():
        j = cls_idx[c]
        current = int(y[:, j].sum())
        needed = max(0, target - current)
        if needed > 0:
            candidates = np.where(y[:, j] == 0)[0]
            # Realistic co-occurrence weights (Flash Loan <-> Oracle / Reentrancy)
            weights = np.ones(len(candidates), dtype=float)
            if c in ("Oracle Manipulation", "Reentrancy"):
                weights += 2.2 * y[candidates, cls_idx["Flash Loan"]]
            elif c == "Logic Error":
                weights += 1.4 * y[candidates, cls_idx["Access Control"]]
            probs = weights / weights.sum()
            chosen = rng.choice(candidates, size=min(needed, len(candidates)), replace=False, p=probs)
            y[chosen, j] = 1

    # Base right-skewed EVM trace distributions
    total_internal_txns = rng.integers(3, 55, size=n_samples) + y[:, cls_idx["Flash Loan"]] * rng.integers(12, 40, size=n_samples)
    unique_addresses = np.clip(
        (total_internal_txns * rng.uniform(0.35, 0.85, size=n_samples)).astype(int)
        + y[:, cls_idx["Flash Loan"]] * rng.integers(4, 14, size=n_samples)
        + y[:, cls_idx["Bridge Exploit"]] * rng.integers(3, 9, size=n_samples),
        2,
        65,
    )
    max_call_depth = np.clip(
        rng.integers(2, 11, size=n_samples)
        + y[:, cls_idx["Reentrancy"]] * rng.integers(4, 10, size=n_samples)
        + y[:, cls_idx["Delegatecall Injection"]] * rng.integers(2, 6, size=n_samples),
        1,
        28,
    )
    recursive_call_detected = (
        (y[:, cls_idx["Reentrancy"]] == 1) & (rng.random(n_samples) < 0.88)
        | (rng.random(n_samples) < 0.06)
    ).astype(int)
    recursive_call_depth = np.where(
        recursive_call_detected == 1,
        rng.integers(2, 14, size=n_samples),
        0,
    )

    delegatecall_count = (
        y[:, cls_idx["Delegatecall Injection"]] * rng.integers(2, 10, size=n_samples)
        + y[:, cls_idx["Access Control"]] * rng.binomial(1, 0.25, size=n_samples)
        + rng.poisson(0.35, size=n_samples)
    )
    selfdestruct_count = (
        y[:, cls_idx["Self-Destruct"]] * rng.integers(1, 4, size=n_samples)
        + rng.binomial(1, 0.03, size=n_samples)
    )
    sstore_count = (
        rng.integers(2, 22, size=n_samples)
        + y[:, cls_idx["Logic Error"]] * rng.integers(5, 25, size=n_samples)
        + y[:, cls_idx["Reentrancy"]] * rng.integers(4, 18, size=n_samples)
        + y[:, cls_idx["Arithmetic Overflow"]] * rng.integers(3, 12, size=n_samples)
    )
    storage_slots_mutated = np.clip(
        (sstore_count * rng.uniform(0.55, 0.95, size=n_samples)).astype(int)
        + y[:, cls_idx["Access Control"]] * rng.integers(2, 8, size=n_samples),
        1,
        None,
    )
    sload_count = (sstore_count * rng.uniform(1.8, 4.2, size=n_samples)).astype(int)

    flash_loan_sig_count = (
        y[:, cls_idx["Flash Loan"]] * rng.integers(1, 6, size=n_samples)
        + rng.binomial(1, 0.05, size=n_samples)
    )
    has_large_borrow_repay = (
        (y[:, cls_idx["Flash Loan"]] == 1) & (rng.random(n_samples) < 0.85)
        | (rng.random(n_samples) < 0.06)
    ).astype(int)

    oracle_read_sig_count = (
        y[:, cls_idx["Oracle Manipulation"]] * rng.integers(2, 12, size=n_samples)
        + y[:, cls_idx["Flash Loan"]] * rng.integers(0, 4, size=n_samples)
        + rng.poisson(0.5, size=n_samples)
    )
    has_price_oracle_before_swap = (
        (y[:, cls_idx["Oracle Manipulation"]] == 1) & (rng.random(n_samples) < 0.82)
        | ((y[:, cls_idx["Front-Running"]] == 1) & (rng.random(n_samples) < 0.45))
        | (rng.random(n_samples) < 0.05)
    ).astype(int)

    swap_sig_count = (
        y[:, cls_idx["Oracle Manipulation"]] * rng.integers(2, 10, size=n_samples)
        + y[:, cls_idx["Front-Running"]] * rng.integers(2, 8, size=n_samples)
        + y[:, cls_idx["Flash Loan"]] * rng.integers(1, 6, size=n_samples)
        + rng.poisson(0.8, size=n_samples)
    )
    admin_sig_count = (
        y[:, cls_idx["Access Control"]] * rng.integers(1, 6, size=n_samples)
        + y[:, cls_idx["Bridge Exploit"]] * rng.integers(1, 4, size=n_samples)
        + rng.poisson(0.25, size=n_samples)
    )
    reverted_calls_count = (
        rng.poisson(0.7, size=n_samples)
        + y[:, cls_idx["Front-Running"]] * rng.integers(1, 5, size=n_samples)
        + y[:, cls_idx["Logic Error"]] * rng.integers(0, 3, size=n_samples)
    )
    create_create2_count = (
        rng.poisson(0.4, size=n_samples)
        + y[:, cls_idx["Self-Destruct"]] * rng.integers(1, 4, size=n_samples)
        + y[:, cls_idx["Delegatecall Injection"]] * rng.integers(0, 3, size=n_samples)
    )
    transfer_count = (
        rng.integers(2, 18, size=n_samples)
        + y[:, cls_idx["Flash Loan"]] * rng.integers(4, 16, size=n_samples)
        + y[:, cls_idx["Bridge Exploit"]] * rng.integers(2, 10, size=n_samples)
        + y[:, cls_idx["Arithmetic Overflow"]] * rng.integers(2, 8, size=n_samples)
    )
    approval_count = rng.poisson(1.2, size=n_samples) + y[:, cls_idx["Access Control"]] * rng.integers(0, 3, size=n_samples)

    total_gas_used = (
        rng.lognormal(mean=12.6, sigma=0.75, size=n_samples)
        + total_internal_txns * rng.uniform(8500, 22000, size=n_samples)
        + sstore_count * 5000.0
    ).astype(int)
    gas_per_internal_txn = np.round(total_gas_used / np.maximum(total_internal_txns, 1), 2)
    call_value_total = np.round(
        rng.lognormal(mean=2.0, sigma=2.2, size=n_samples)
        * (1.0 + 1.5 * y[:, cls_idx["Reentrancy"]] + 1.2 * y[:, cls_idx["Bridge Exploit"]]),
        4,
    )
    balance_change_magnitude = np.round(
        rng.lognormal(mean=3.5, sigma=1.8, size=n_samples)
        + y[:, cls_idx["Arithmetic Overflow"]] * rng.lognormal(mean=6.0, sigma=1.2, size=n_samples)
        + y[:, cls_idx["Flash Loan"]] * rng.lognormal(mean=5.0, sigma=1.1, size=n_samples),
        4,
    )
    cross_contract_call_ratio = np.round(
        np.clip(unique_addresses / np.maximum(total_internal_txns, 1), 0.05, 1.0),
        4,
    )

    pre_audit_status = rng.binomial(1, 0.42, size=n_samples)
    chain_choices = rng.choice(len(CHAIN_EVM_REPLAY_5), size=n_samples, p=[0.46, 0.24, 0.12, 0.11, 0.07])
    chain_names = [CHAIN_EVM_REPLAY_5[idx] for idx in chain_choices]
    loss_amount_log = np.round(rng.normal(loc=13.5, scale=1.9, size=n_samples), 4)

    # Protocol families (some protocols repeat across 2 incidents to test GroupKFold)
    n_protocols = max(25, int(round(n_samples * 0.72)))
    proto_pool = [f"ProtoFamily_{k:03d}" for k in range(1, n_protocols + 1)]
    assigned_protos = list(proto_pool)
    while len(assigned_protos) < n_samples:
        assigned_protos.append(proto_pool[int(rng.integers(0, len(proto_pool)))])
    rng.shuffle(assigned_protos)

    start_ts = pd.Timestamp("2020-04-01").value // 10**9
    end_ts = pd.Timestamp("2025-11-30").value // 10**9
    rand_ts = np.sort(rng.integers(start_ts, end_ts, size=n_samples))
    dates = pd.to_datetime(rand_ts, unit="s").strftime("%Y-%m-%d")

    df = pd.DataFrame({
        "incident_id": [f"EVD-{i+1:03d}" for i in range(n_samples)],
        "protocol_group": assigned_protos[:n_samples],
        "incident_date": dates,
        "tx_hash": [f"0x{rng.integers(10**15, 10**16 - 1):016x}{i:048x}" for i in range(n_samples)],
        "chain_name": chain_names,
        "is_synthetic_dry_run": True,
        "unique_addresses_called": unique_addresses,
        "delegatecall_count": delegatecall_count,
        "storage_slots_mutated": storage_slots_mutated,
        "sstore_count": sstore_count,
        "selfdestruct_count": selfdestruct_count,
        "has_price_oracle_before_swap": has_price_oracle_before_swap,
        "total_gas_used": total_gas_used,
        "recursive_call_detected": recursive_call_detected,
        "total_internal_txns": total_internal_txns,
        "sload_count": sload_count,
        "flash_loan_sig_count": flash_loan_sig_count,
        "admin_sig_count": admin_sig_count,
        "has_large_borrow_repay": has_large_borrow_repay,
        "oracle_read_sig_count": oracle_read_sig_count,
        "reverted_calls_count": reverted_calls_count,
        "gas_per_internal_txn": gas_per_internal_txn,
        "swap_sig_count": swap_sig_count,
        "call_value_total": call_value_total,
        "recursive_call_depth": recursive_call_depth,
        "create_create2_count": create_create2_count,
        "transfer_count": transfer_count,
        "balance_change_magnitude": balance_change_magnitude,
        "cross_contract_call_ratio": cross_contract_call_ratio,
        "max_call_depth": max_call_depth,
        "approval_count": approval_count,
        "pre_audit_status": pre_audit_status,
        "loss_amount_log": loss_amount_log,
        "chain_id": chain_choices.astype(int),
    })

    for j, name in enumerate(EXPLOIT_PATTERNS_10):
        df[name] = y[:, j]

    return df
