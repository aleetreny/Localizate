from __future__ import annotations

import unittest

import numpy as np
import pandas as pd

from localizate.continuity import (
    activity_references,
    compute_horizon_metrics,
    measure_continuity,
    mid_percentile,
    prior_strength,
    section_estimates,
)
from localizate.section_keys import normalize_admin_code, normalize_section_key_series
from localizate.socioeconomics import _resolve_reference_year
from localizate.survival_baseline import calibrate_training_horizons, fit_imputation, restrict_followup
from localizate.survival_hpo import _objective_from_aggregate
from localizate.survival_rolling_backtest import rank_variants


def snapshot(values):
    return pd.DataFrame(values, columns=["open", "category_code"]).astype({"open": "boolean"})


class ContinuityTests(unittest.TestCase):
    def test_closed_at_origin_is_ineligible_and_failure_is_absorbing(self):
        start = snapshot([(False, "a"), (True, None)] + [(True, "a")] * 5)
        first = snapshot([(True, "a")] * 2 + [(False, None), (True, "b"), (True, None), (True, "a"), (True, "a")])
        last = snapshot([(True, "a")] * 5 + [(False, None), (True, "a")])
        cohort = measure_continuity(start, first, last)
        self.assertEqual(cohort.index.tolist(), [2, 3, 4, 5, 6])
        self.assertEqual(cohort.observed.tolist(), [True, True, False, True, True])
        self.assertEqual(cohort.loc[cohort.observed, "same_24"].tolist(), [False, False, False, True])

    def test_unknown_status_is_not_failure_or_success(self):
        start = snapshot([(True, "x"), (True, "x")])
        result = measure_continuity(start, start, snapshot([(None, "x")]))
        self.assertFalse(result.observed.any())

    def test_event_at_horizon_is_a_failure_but_censor_at_horizon_is_observed(self):
        d = pd.Series([11, 12, 12, 13, None, 20])
        e = pd.Series([0, 1, 0, 1, 1, None])
        self.assertEqual(compute_horizon_metrics(d, e, horizon=12), (3, 2 / 3))

    def test_shrinkage_and_fallback_preserve_horizon_order(self):
        data = pd.DataFrame({
            "id_local": range(20), "section_key": ["01001"] * 10 + ["01002"] * 10,
            "barrio_code": "011", "same_12": [1] * 14 + [0] * 6, "same_24": [1] * 8 + [0] * 2 + [1] * 2 + [0] * 8,
        })
        sections = pd.DataFrame({"section_key": ["01001", "01002", "01003"], "barrio_code": "011"})
        estimates = section_estimates(sections, data)
        self.assertEqual(estimates.continuity_support.tolist(), [10, 10, 20])
        self.assertEqual(estimates.continuity_zone.tolist(), ["section", "section", "barrio"])
        self.assertTrue(estimates.expected_survival_24m.le(estimates.expected_survival_12m).all())
        self.assertLess(estimates.expected_survival_24m.iloc[0], 0.8)
        self.assertGreater(estimates.expected_survival_24m.iloc[1], 0.2)
        self.assertTrue(np.isinf(prior_strength(data.assign(same_24=1))))

    def test_unsupported_activities_are_not_promoted(self):
        data = pd.DataFrame({
            "id_local": range(100), "section_key": ["01001"] * 10 + ["01002"] * 90,
            "barrio_code": ["011"] * 10 + ["012"] * 90, "district_code": "01",
            "category_code": ["x"] * 94 + ["y"] * 6, "same_12": 1, "same_24": 1,
        })
        labels = pd.DataFrame({"macro_category_code": ["x", "y"], "investable": True,
                               "macro_category_name": ["X", "Y"], "web_supercategory": "a", "web_category": "b"})
        refs = activity_references(data, labels)
        self.assertEqual(len(refs["011"]), 1)
        self.assertEqual(refs["011"][0]["source_zone"], "district")
        self.assertEqual(refs["011"][0]["n_locales"], 94)
        self.assertEqual(refs["012"][0]["source_zone"], "barrio")

    def test_decimal_admin_ids_are_not_truncated(self):
        self.assertEqual(normalize_admin_code(2.0, width=2), "02")
        self.assertEqual(normalize_admin_code("22,0", width=3), "022")
        for value in ("22.1", "a2", 123, None, pd.NA):
            self.assertIsNone(normalize_admin_code(value, width=2))
        self.assertEqual(normalize_section_key_series(pd.Series([2085.0])).iloc[0], "02085")

    def test_midrank_has_no_order_dependence(self):
        self.assertEqual(mid_percentile(pd.Series([4, 4, 1, 6])).tolist(), [0.5, 0.5, 0.125, 0.875])

    def test_future_labels_and_missing_features(self):
        data = pd.DataFrame({"first_seen_period": ["2020-01", "2020-01", "2020-05", "2021-01"],
                             "split": ["train", "train", "valid", "test"], "duration_months": [3, 4, 24, 16],
                             "event_observed": [1, 1, 1, 1]})
        out = restrict_followup(data)
        self.assertEqual(out.duration_months.tolist(), [3, 4, 8, 16])
        self.assertEqual(out.event_observed.tolist(), [1, 0, 0, 1])
        self.assertEqual(fit_imputation(pd.DataFrame({"x": [1, None, 8, 500]}), out.split)["x"], 1)
        years = list(range(2015, 2025))
        self.assertTrue(pd.isna(_resolve_reference_year(2019, years)))
        self.assertEqual(_resolve_reference_year(2026, years), 2023)

    def test_calibration_is_ordered_and_does_not_learn_from_later_rows(self):
        data = pd.DataFrame({"first_seen_period": ["2019-01"] * 3 + ["2022-01", "2022-02"],
                             "split": ["train"] * 4 + ["valid"], "duration_months": [36, 14, 6, 1, 1],
                             "risk_score": [0, 1, 2, 0, 0], "event_observed": [0, 1, 1, 1, 1]})
        p = calibrate_training_horizons(data, horizons=(6, 12, 24))
        self.assertEqual(p[6].tolist(), [0, 0, 1, 0, 0])
        self.assertEqual(p[24].tolist(), [0, 1, 1, 0, 0])
        self.assertTrue((p[6].le(p[12]) & p[12].le(p[24])).all())

    def test_holdout_cannot_choose_a_model(self):
        a = {"valid_uno": {"mean": 0.6}, "valid_dynamic_auc_mean": {"mean": 0.7}, "test_uno": {"mean": 0.95}}
        b = {**a, "test_uno": {"mean": 0.01}}
        self.assertEqual(_objective_from_aggregate(a), _objective_from_aggregate(b))
        b["valid_uno"] = {"mean": 0.7}
        self.assertEqual(rank_variants({"a": a, "b": b, "bad": {}})[0]["variant"], "b")
