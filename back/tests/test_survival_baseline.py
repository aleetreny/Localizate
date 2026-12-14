from __future__ import annotations

import unittest

import pandas as pd

from localizate.survival_baseline import (
    apply_training_policies,
    assign_temporal_split,
    assign_temporal_split_adaptive,
    assign_temporal_split_event_quantiles,
    binary_auc,
    binary_brier,
    build_feature_frame,
    compute_horizon_metrics,
    evaluate_quality_gate,
    sampled_concordance_index,
    score_to_probability,
)


class SurvivalBaselineTests(unittest.TestCase):
    def test_assign_temporal_split(self) -> None:
        periods = pd.Series(["2022-12", "2023-01", "2024-11", "2025-01"], dtype="string")
        split = assign_temporal_split(periods)
        self.assertEqual(split.tolist(), ["train", "valid", "valid", "test"])

    def test_apply_training_policies_excludes_transition_and_imputes_renta(self) -> None:
        abt = pd.DataFrame(
            {
                "id_local": [1, 2, 3],
                "first_seen_period": ["2026-01", "2023-04", "2024-02"],
                "coord_transform_status_start": ["transition_requires_review", "transformed", "transformed"],
                "section_key_start": ["01001", "01002", "02001"],
                "renta_best_eur_start": [None, 1200.0, None],
            }
        )
        result = apply_training_policies(abt, transition_policy="exclude_transition", renta_max_year=2023)
        dataset = result["dataset"]

        self.assertEqual(len(dataset), 2)
        self.assertTrue((dataset["coord_transform_status_start"] != "transition_requires_review").all())
        self.assertEqual(dataset.renta_effective_eur.iloc[0], 1200.0)
        self.assertTrue(pd.isna(dataset.renta_effective_eur.iloc[1]))

    def test_sampled_concordance_index_returns_valid_range(self) -> None:
        duration = pd.Series([2, 4, 6, 8])
        event = pd.Series([1, 1, 1, 0])
        risk = pd.Series([0.9, 0.7, 0.3, 0.1])
        c_index = sampled_concordance_index(duration, event, risk, max_pairs=5000, seed=1)
        self.assertGreaterEqual(c_index, 0.0)
        self.assertLessEqual(c_index, 1.0)

    def test_assign_temporal_split_adaptive_creates_all_splits(self) -> None:
        df = pd.DataFrame(
            {
                "first_seen_period": ["2022-01", "2022-02", "2023-01", "2023-02", "2024-01", "2024-02"],
                "event_observed": [0, 1, 0, 1, 0, 1],
            }
        )
        split = assign_temporal_split_adaptive(
            df,
            period_col="first_seen_period",
            event_col="event_observed",
            min_events_valid=1,
            min_events_test=1,
            min_rows_valid=1,
            min_rows_test=1,
        )
        self.assertTrue((split == "train").any())
        self.assertTrue((split == "valid").any())
        self.assertTrue((split == "test").any())

    def test_assign_temporal_split_adaptive_never_leaves_train_empty(self) -> None:
        df = pd.DataFrame(
            {
                "first_seen_period": [
                    "2015-01",
                    "2016-01",
                    "2017-01",
                    "2018-01",
                    "2019-01",
                    "2020-01",
                    "2021-01",
                    "2022-01",
                    "2023-01",
                    "2024-01",
                    "2025-01",
                ],
                "event_observed": [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
            }
        )
        split = assign_temporal_split_adaptive(
            df,
            period_col="first_seen_period",
            event_col="event_observed",
            min_events_valid=3,
            min_events_test=3,
            min_rows_valid=3,
            min_rows_test=3,
        )
        self.assertTrue((split == "train").any())
        self.assertTrue((split == "valid").any())
        self.assertTrue((split == "test").any())

    def test_quality_gate_detects_missing_events_or_nan_metrics(self) -> None:
        metrics = {
            "split_event_counts": {"train": 10, "valid": 2, "test": 0},
            "c_index": {"train": 0.6, "valid": 0.55, "test": float("nan")},
        }
        gate = evaluate_quality_gate(metrics)
        self.assertEqual(gate["status"], "review_required")

    def test_quantile_split_ignores_future_events(self) -> None:
        df = pd.DataFrame(
            {
                "first_seen_period": ["2022-01", "2022-02", "2023-01", "2023-02", "2024-01", "2025-01"],
                "event_observed": [0, 1, 0, 1, 1, 0],
            }
        )
        split = assign_temporal_split_event_quantiles(
            df,
            period_col="first_seen_period",
            event_col="event_observed",
            q_valid=0.5,
            q_test=0.8,
        )
        other = assign_temporal_split_event_quantiles(
            df.assign(event_observed=0), period_col="first_seen_period", event_col="event_observed",
            q_valid=0.5, q_test=0.8,
        )
        pd.testing.assert_series_equal(split, other)
        self.assertTrue((split == "valid").any())
        self.assertTrue((split == "test").any())

    def test_binary_auc_and_brier_return_finite(self) -> None:
        y = pd.Series([0, 0, 1, 1])
        score = pd.Series([0.1, 0.3, 0.7, 0.9])
        prob = score_to_probability(score)
        auc = binary_auc(y, score)
        brier = binary_brier(y, prob)
        self.assertGreaterEqual(auc, 0.0)
        self.assertLessEqual(auc, 1.0)
        self.assertGreaterEqual(brier, 0.0)

    def test_immature_cohorts_cannot_contribute_only_early_failures(self):
        df = pd.DataFrame({"split": ["test"] * 3, "duration_months": [1, 3, 18], "event_observed": [1, 1, 0],
                           "available_months": [2, 15, 17], "score": [1, 1, 0], "prob": [1, 1, 0]})
        test = compute_horizon_metrics(df, split_col="split", duration_col="duration_months",
                                       event_col="event_observed", score_col="score", prob_col="prob",
                                       horizons=(12, 24))["test"]
        self.assertEqual(test["h12"]["rows"], 2)
        self.assertEqual(test["h24"]["rows"], 0)
        gate = evaluate_quality_gate({
            "split_event_counts": {"train": 10, "valid": 10, "test": 10},
            "split_counts": {"test": 100}, "minimum_support": {"test": {"events": 5, "rows": 50}},
            "c_index": {"train": .60, "valid": .60, "test": .60}, "horizon_metrics": {"test": test},
        })
        self.assertEqual(gate["status"], "review_required")

    def test_compute_horizon_metrics_structure(self) -> None:
        df = pd.DataFrame(
            {
                "split": ["train", "train", "valid", "test"],
                "duration_months": [3, 20, 8, 12],
                "event_observed": [1, 0, 1, 1],
                "risk_score": [0.8, 0.1, 0.6, 0.7],
                "risk_probability_12m": [0.7, 0.2, 0.6, 0.65],
            }
        )
        metrics = compute_horizon_metrics(
            df,
            split_col="split",
            duration_col="duration_months",
            event_col="event_observed",
            score_col="risk_score",
            prob_col="risk_probability_12m",
            horizons=(6, 12),
        )
        self.assertIn("train", metrics)
        self.assertIn("h6", metrics["train"])

    def test_build_feature_frame_preserves_missing_when_requested(self) -> None:
        df = pd.DataFrame(
            {
                "first_seen_period": ["2016-05", "2021-11"],
                "renta_effective_eur": [1000.0, None],
                "renta_carry_forward_years": [0, 1],
                "share_foreign_start": [0.1, None],
                "share_age_00_14_start": [0.2, None],
                "share_age_15_29_start": [0.2, None],
                "share_age_30_44_start": [0.2, None],
                "share_age_45_64_start": [0.2, None],
                "share_age_65_plus_start": [0.2, None],
                "share_male_start": [0.5, None],
                "age_mean_start": [40.0, None],
                "total_population_start": [1000.0, None],
                "population_density_km2_start": [5000.0, None],
                "padron_lag_months_start": [0, None],
                "geometry_available_start": [1, None],
                "h3_cell_start": ["abc", None],
                "n_divisions_start": [1, None],
                "n_epigrafes_start": [1, None],
                "n_activity_categories_start": [1, None],
                "section_local_count_start": [20, None],
                "section_unique_division_count_start": [5, None],
                "section_unique_activity_category_count_start": [4, None],
                "section_single_division_share_start": [0.5, None],
                "section_same_division_local_count_start": [3, None],
                "section_same_division_share_start": [0.15, None],
                "section_same_activity_category_local_count_start": [2, None],
                "section_same_activity_category_share_start": [0.10, None],
                "section_entry_count_3m_start": [1, None],
                "section_entry_count_6m_start": [2, None],
                "section_entry_count_12m_start": [3, None],
                "section_exit_count_3m_start": [1, None],
                "section_exit_count_6m_start": [2, None],
                "section_exit_count_12m_start": [4, None],
                "section_entry_rate_12m_start": [0.15, None],
                "section_exit_rate_12m_start": [0.20, None],
                "section_net_flow_12m_start": [-1, None],
                "section_turnover_rate_12m_start": [0.35, None],
                "section_division_hhi_start": [0.30, None],
                "section_division_top_share_start": [0.45, None],
                "section_activity_category_hhi_start": [0.25, None],
                "section_activity_category_top_share_start": [0.40, None],
                "section_local_count_delta_12m_start": [2, None],
                "total_population_delta_12m_start": [10, None],
                "share_foreign_delta_12m_start": [0.01, None],
                "share_age_15_29_delta_12m_start": [0.02, None],
                "population_density_km2_delta_12m_start": [100.0, None],
                "renta_best_eur_delta_12m_start": [50.0, None],
                "avisos_district_per_1000_prev_year": [4.0, None],
                "avisos_barrio_per_1000_prev_year": [2.0, None],
                "avisos_barrio_share_of_district_prev_year": [0.5, None],
                "metro_distance_m_start": [250.0, None],
                "metro_access_count_500m_start": [2.0, None],
                "metro_access_count_1000m_start": [4.0, None],
                "missing_metro_distance_start": [0.0, 1.0],
            }
        )

        raw = build_feature_frame(df, fill_missing=False)
        filled = build_feature_frame(df, fill_missing=True)

        self.assertTrue(pd.isna(raw.loc[1, "share_foreign_start"]))
        self.assertFalse(pd.isna(filled.loc[1, "share_foreign_start"]))
        self.assertEqual(raw.loc[0, "cohort_2015_2017"], 1.0)
        self.assertEqual(raw.loc[1, "cohort_2020_2021"], 1.0)
        self.assertAlmostEqual(raw.loc[0, "section_entry_rate_12m_start"], 0.15)
        self.assertAlmostEqual(raw.loc[0, "section_activity_category_hhi_start"], 0.25)

    def test_build_feature_frame_supports_activity_pruned_profile(self) -> None:
        df = pd.DataFrame(
            {
                "first_seen_period": ["2019-05"],
                "renta_effective_eur": [1000.0],
                "renta_carry_forward_years": [0],
                "share_foreign_start": [0.1],
                "share_age_00_14_start": [0.2],
                "share_age_15_29_start": [0.2],
                "share_age_30_44_start": [0.2],
                "share_age_45_64_start": [0.2],
                "share_age_65_plus_start": [0.2],
                "share_male_start": [0.5],
                "age_mean_start": [40.0],
                "total_population_start": [1000.0],
                "population_density_km2_start": [5000.0],
                "padron_lag_months_start": [0],
                "geometry_available_start": [1],
                "h3_cell_start": ["abc"],
                "n_divisions_start": [1],
                "n_epigrafes_start": [1],
                "n_activity_categories_start": [1],
                "section_local_count_start": [20],
                "section_unique_division_count_start": [5],
                "section_unique_activity_category_count_start": [4],
                "section_single_division_share_start": [0.5],
                "section_same_division_local_count_start": [3],
                "section_same_division_share_start": [0.15],
                "section_same_activity_category_local_count_start": [2],
                "section_same_activity_category_share_start": [0.10],
                "section_entry_count_3m_start": [1],
                "section_entry_count_6m_start": [2],
                "section_entry_count_12m_start": [3],
                "section_exit_count_3m_start": [1],
                "section_exit_count_6m_start": [2],
                "section_exit_count_12m_start": [4],
                "section_entry_rate_12m_start": [0.15],
                "section_exit_rate_12m_start": [0.20],
                "section_net_flow_12m_start": [-1],
                "section_turnover_rate_12m_start": [0.35],
                "section_division_hhi_start": [0.30],
                "section_division_top_share_start": [0.45],
                "section_activity_category_hhi_start": [0.25],
                "section_activity_category_top_share_start": [0.40],
                "section_local_count_delta_12m_start": [2],
                "total_population_delta_12m_start": [10],
                "share_foreign_delta_12m_start": [0.01],
                "share_age_15_29_delta_12m_start": [0.02],
                "population_density_km2_delta_12m_start": [100.0],
                "renta_best_eur_delta_12m_start": [50.0],
                "avisos_district_per_1000_prev_year": [4.0],
                "avisos_barrio_per_1000_prev_year": [2.0],
                "avisos_barrio_share_of_district_prev_year": [0.5],
                "metro_distance_m_start": [250.0],
                "metro_access_count_500m_start": [2.0],
                "metro_access_count_1000m_start": [4.0],
                "missing_metro_distance_start": [0.0],
                "activity_category_code_start": ["bar_cafe"],
            }
        )

        full = build_feature_frame(df, feature_profile="full")
        pruned = build_feature_frame(df, feature_profile="activity_survival_pruned")

        self.assertIn("avisos_district_per_1000_prev_year", full.columns)
        self.assertIn("cohort_2018_2019", full.columns)
        self.assertIn("section_local_count_start", full.columns)
        self.assertNotIn("avisos_district_per_1000_prev_year", pruned.columns)
        self.assertNotIn("cohort_2018_2019", pruned.columns)
        self.assertNotIn("section_local_count_start", pruned.columns)
        self.assertIn("metro_distance_m_start", pruned.columns)
        self.assertIn("macro_category__bar_cafe", pruned.columns)


if __name__ == "__main__":
    unittest.main()
