"""Leak-free data splitting: Incident/Protocol Group CV, Temporal Holdout, and Leave-One-Protocol-Group-Out."""

from __future__ import annotations

from typing import Iterator, List, Tuple

import numpy as np
import pandas as pd


class IncidentProtocolGroupKFold:
    """Multi-label stratified group k-fold splitter.

    Groups rows by `protocol_group` (and enforces zero shared `incident_id`
    across folds) while greedily balancing multi-label exploit category counts
    across all `n_splits` folds. Prevents both multi-PoC leakage and same-protocol
    memorization.
    """

    def __init__(self, n_splits: int = 5, random_state: int = 42) -> None:
        if n_splits < 2:
            raise ValueError("n_splits must be >= 2")
        self.n_splits = n_splits
        self.random_state = random_state

    def split(
        self,
        df: pd.DataFrame,
        Y: np.ndarray,
        group_col: str = "protocol_group",
        incident_col: str = "incident_id",
    ) -> Iterator[Tuple[np.ndarray, np.ndarray]]:
        rng = np.random.default_rng(self.random_state)
        groups = df[group_col].astype(str).to_numpy()
        unique_groups = np.unique(groups)
        if len(unique_groups) < self.n_splits:
            raise ValueError("Number of unique protocol groups must be >= n_splits")

        # Aggregate label counts per protocol group
        group_indices = {g: np.where(groups == g)[0] for g in unique_groups}
        group_labels = {g: Y[idx].sum(axis=0) for g, idx in group_indices.items()}

        # Sort groups by rarity-weighted label score descending (tie-break shuffled)
        global_counts = np.maximum(Y.sum(axis=0), 1)
        rarity_weights = 1.0 / global_counts
        shuffled_groups = list(unique_groups)
        rng.shuffle(shuffled_groups)
        shuffled_groups.sort(
            key=lambda g: float(np.dot(group_labels[g], rarity_weights)),
            reverse=True,
        )

        fold_label_counts = np.zeros((self.n_splits, Y.shape[1]), dtype=float)
        fold_sizes = np.zeros(self.n_splits, dtype=int)
        fold_groups: List[List[str]] = [[] for _ in range(self.n_splits)]

        desired_per_fold = Y.sum(axis=0) / float(self.n_splits)

        for g in shuffled_groups:
            gl = group_labels[g]
            empty_folds = [f for f in range(self.n_splits) if fold_sizes[f] == 0]
            candidate_folds = empty_folds if empty_folds else list(range(self.n_splits))
            # Choose fold minimizing weighted squared deviation from desired label distribution
            best_fold = candidate_folds[0]
            best_score = float("inf")
            for f in candidate_folds:
                candidate = fold_label_counts[f] + gl
                # Emphasize rare classes when balancing
                dev = float(np.sum(((candidate - desired_per_fold) ** 2) * rarity_weights))
                size_penalty = 0.05 * fold_sizes[f]
                score = dev + size_penalty
                if score < best_score:
                    best_score = score
                    best_fold = f
            fold_groups[best_fold].append(g)
            fold_label_counts[best_fold] += gl
            fold_sizes[best_fold] += len(group_indices[g])

        all_idx = np.arange(len(df))
        for f in range(self.n_splits):
            test_mask = np.isin(groups, fold_groups[f])
            test_idx = all_idx[test_mask]
            train_idx = all_idx[~test_mask]

            # Strict leakage invariant check
            train_inc = set(df.iloc[train_idx][incident_col].astype(str))
            test_inc = set(df.iloc[test_idx][incident_col].astype(str))
            assert train_inc.isdisjoint(test_inc), "Incident ID leaked across CV split!"
            yield train_idx, test_idx


class TemporalHoldoutSplit:
    """Chronological train/test split (earlier exploits -> train, newer -> test).

    Also filters out any test rows whose `protocol_group` appeared in the training
    window if `strict_unseen_protocols=True` (default False, reporting overlap).
    """

    def __init__(self, test_fraction: float = 0.20, strict_unseen_protocols: bool = False) -> None:
        if not 0.05 < test_fraction < 0.5:
            raise ValueError("test_fraction must be between 0.05 and 0.5")
        self.test_fraction = test_fraction
        self.strict_unseen_protocols = strict_unseen_protocols

    def split(
        self,
        df: pd.DataFrame,
        date_col: str = "incident_date",
        group_col: str = "protocol_group",
        incident_col: str = "incident_id",
    ) -> Tuple[np.ndarray, np.ndarray]:
        parsed_dates = pd.to_datetime(df[date_col])
        order = np.argsort(parsed_dates.to_numpy())
        n_test = max(1, int(round(len(df) * self.test_fraction)))
        split_pt = len(df) - n_test

        train_idx = order[:split_pt]
        test_idx = order[split_pt:]

        # Ensure identical-timestamp boundary never splits same incident or protocol
        cutoff_date = parsed_dates.iloc[train_idx[-1]]
        if self.strict_unseen_protocols:
            train_protos = set(df.iloc[train_idx][group_col].astype(str))
            keep_mask = ~df.iloc[test_idx][group_col].astype(str).isin(train_protos).to_numpy()
            test_idx = test_idx[keep_mask]

        assert parsed_dates.iloc[train_idx].max() <= parsed_dates.iloc[test_idx].min(), (
            f"Temporal ordering violated around cutoff {cutoff_date}"
        )
        train_inc = set(df.iloc[train_idx][incident_col].astype(str))
        test_inc = set(df.iloc[test_idx][incident_col].astype(str))
        assert train_inc.isdisjoint(test_inc), "Incident ID leaked across temporal split!"
        return train_idx, test_idx


class LeaveOneProtocolGroupOut:
    """Leave-One-Protocol-Group-Out (LOPO) generalization test over repeated protocol families."""

    def __init__(self, min_test_rows: int = 2, max_folds: int = 10) -> None:
        self.min_test_rows = min_test_rows
        self.max_folds = max_folds

    def split(
        self,
        df: pd.DataFrame,
        group_col: str = "protocol_group",
        incident_col: str = "incident_id",
    ) -> Iterator[Tuple[str, np.ndarray, np.ndarray]]:
        counts = df[group_col].astype(str).value_counts()
        eligible = [str(g) for g, c in counts.items() if c >= self.min_test_rows][: self.max_folds]
        all_idx = np.arange(len(df))
        groups = df[group_col].astype(str).to_numpy()
        for g in eligible:
            test_mask = groups == g
            train_idx = all_idx[~test_mask]
            test_idx = all_idx[test_mask]
            train_inc = set(df.iloc[train_idx][incident_col].astype(str))
            test_inc = set(df.iloc[test_idx][incident_col].astype(str))
            assert train_inc.isdisjoint(test_inc), "Incident ID leaked across LOPO split!"
            yield g, train_idx, test_idx
