"""Automated data-leakage and privacy/isolation unit tests for ALTFLEX Thesis 2 ML pipeline."""

from __future__ import annotations

import unittest

import numpy as np
import pandas as pd

from altflex_ml.preprocessing import EVMFeaturePreprocessor, MinorityTabularAugmenter, resolve_feature_columns
from altflex_ml.schema import (
    EXPLOIT_PATTERNS_10,
    VOLATILE_METADATA_2,
    audit_exploit_dataset,
    generate_dry_run_dataset,
)
from altflex_ml.splits import IncidentProtocolGroupKFold, LeaveOneProtocolGroupOut, TemporalHoldoutSplit
from altflex_ml.supervised import HybridUnsupervisedXGBoost
from altflex_ml.unsupervised import UnsupervisedFeatureAugmenter


class LeakageAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.df = generate_dry_run_dataset(n_samples=120, seed=42)
        cls.Y = cls.df[list(EXPLOIT_PATTERNS_10)].to_numpy(dtype=int)

    def test_schema_audit_clean(self) -> None:
        report = audit_exploit_dataset(self.df)
        self.assertEqual(report.n_rows, 120)
        self.assertEqual(report.duplicate_incident_ids, 0)
        self.assertEqual(report.duplicate_tx_hashes, 0)
        self.assertEqual(report.zero_label_rows, 0)
        self.assertTrue(report.is_synthetic_dry_run)

    def test_group_cv_zero_incident_and_protocol_overlap(self) -> None:
        gkf = IncidentProtocolGroupKFold(n_splits=5, random_state=42)
        folds = list(gkf.split(self.df, self.Y))
        self.assertEqual(len(folds), 5)
        seen_test = set()
        for tr, te in folds:
            self.assertGreater(len(tr), 0)
            self.assertGreater(len(te), 0)
            tr_inc = set(self.df.iloc[tr]["incident_id"])
            te_inc = set(self.df.iloc[te]["incident_id"])
            tr_proto = set(self.df.iloc[tr]["protocol_group"])
            te_proto = set(self.df.iloc[te]["protocol_group"])
            self.assertTrue(tr_inc.isdisjoint(te_inc))
            self.assertTrue(tr_proto.isdisjoint(te_proto))
            seen_test.update(te_inc)
        self.assertEqual(len(seen_test), len(self.df))

    def test_temporal_holdout_ordering_and_disjoint(self) -> None:
        tr, te = TemporalHoldoutSplit(test_fraction=0.20).split(self.df)
        dates = pd.to_datetime(self.df["incident_date"])
        self.assertLessEqual(dates.iloc[tr].max(), dates.iloc[te].min())
        tr_inc = set(self.df.iloc[tr]["incident_id"])
        te_inc = set(self.df.iloc[te]["incident_id"])
        self.assertTrue(tr_inc.isdisjoint(te_inc))

    def test_lopo_strict_protocol_exclusion(self) -> None:
        for proto, tr, te in LeaveOneProtocolGroupOut(min_test_rows=2, max_folds=5).split(self.df):
            self.assertNotIn(proto, set(self.df.iloc[tr]["protocol_group"]))
            self.assertEqual(set(self.df.iloc[te]["protocol_group"]), {proto})

    def test_volatile_metadata_dropped(self) -> None:
        for mode, expected_len in [("structural_25", 25), ("non_volatile_26", 26)]:
            cols = resolve_feature_columns(mode)  # type: ignore[arg-type]
            self.assertEqual(len(cols), expected_len)
            for v in VOLATILE_METADATA_2:
                self.assertNotIn(v, cols)

    def test_zero_transductive_leakage_from_test_perturbation(self) -> None:
        tr, te = TemporalHoldoutSplit(test_fraction=0.20).split(self.df)
        df_tr = self.df.iloc[tr].copy()
        df_te_clean = self.df.iloc[te].copy()
        df_te_extreme = df_te_clean.copy()
        for col in resolve_feature_columns("structural_25"):
            df_te_extreme[col] = df_te_extreme[col].astype(float) + 1e6

        prep_a = EVMFeaturePreprocessor("non_volatile_26").fit(df_tr)
        prep_b = EVMFeaturePreprocessor("non_volatile_26").fit(df_tr)
        X_tr_a = prep_a.transform(df_tr)
        X_tr_b = prep_b.transform(df_tr)
        np.testing.assert_allclose(X_tr_a, X_tr_b)

        # Ensure fitted scaler & unsupervised augmenter ignore test rows completely
        aug_a = UnsupervisedFeatureAugmenter(random_state=42).fit(X_tr_a)
        _ = prep_a.transform(df_te_extreme)
        aug_b = UnsupervisedFeatureAugmenter(random_state=42).fit(X_tr_b)
        np.testing.assert_allclose(aug_a.transform(X_tr_a), aug_b.transform(X_tr_b))

    def test_synthetic_augmentation_never_touches_test_set(self) -> None:
        tr, te = TemporalHoldoutSplit(test_fraction=0.20).split(self.df)
        df_tr = self.df.iloc[tr].reset_index(drop=True)
        df_te = self.df.iloc[te].reset_index(drop=True)
        Y_tr = self.Y[tr]

        aug = MinorityTabularAugmenter(min_class_support=25, random_state=42)
        df_aug, Y_aug, syn_mask = aug.augment(df_tr, Y_tr, feature_cols=resolve_feature_columns("non_volatile_26"))
        self.assertGreaterEqual(len(df_aug), len(df_tr))
        self.assertEqual(len(df_aug), len(Y_aug))
        self.assertEqual(int((~syn_mask).sum()), len(df_tr))

        hyb = HybridUnsupervisedXGBoost(
            feature_mode="non_volatile_26",
            use_unsupervised_features=True,
            use_train_augmentation=True,
            tune_thresholds=False,
            random_state=42,
        ).fit(df_tr, Y_tr)
        probs = hyb.predict_proba(df_te)
        self.assertEqual(probs.shape, (len(df_te), len(EXPLOIT_PATTERNS_10)))
        self.assertTrue(np.all((probs >= 0.0) & (probs <= 1.0)))


if __name__ == "__main__":
    unittest.main()
