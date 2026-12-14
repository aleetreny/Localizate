"""Rebuild cohorts and check what happens if historical rates are used as forecasts."""
from __future__ import annotations

import json
from pathlib import Path
import sys

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from localizate.continuity import (
    BASE, CENSUS, CONTROL_PERIODS, load_cohort, located_cohort, prior_strength, section_estimates,
)


def first_interruption(period: str, data: pd.DataFrame) -> dict[str, int]:
    """Status at the first failed check. Still open means a different category."""
    interrupted = data.loc[data.same_24.eq(0)]
    counts = pd.Series(dtype="int64")
    for months, mask in [(12, interrupted.same_12.eq(0)), (24, interrupted.same_12.eq(1))]:
        check = pd.Period(period, freq="M") + months
        status = pd.read_csv(CENSUS / f"{check}.csv.gz", usecols=["id_local", "desc_situacion_local"])
        labels = status.dropna(subset=["id_local"]).set_index("id_local", verify_integrity=True).desc_situacion_local
        selected = labels.reindex(interrupted.loc[mask, "id_local"]).fillna("Sin dato")
        counts = counts.add(selected.value_counts(), fill_value=0)
    if int(counts.sum()) != len(interrupted):
        raise ValueError("Inconsistent first-interruption counts")
    return counts.astype(int).to_dict()


def describe(raw: pd.DataFrame, data: pd.DataFrame) -> dict:
    successes = int(raw.same_24[raw.observed].sum())
    missing = int((~raw.observed).sum())
    return {
        "eligible": len(raw), "unresolved": missing, "located": len(data),
        "known_without_section": int(raw.observed.sum() - len(data)),
        "without_hex": int(data.h3_cell.isna().sum()),
        "observed_12m": float(data.same_12.mean()), "observed_24m": float(data.same_24.mean()),
        "successes_24m": int(data.same_24.sum()),
        "eligible_24m_sensitivity": [successes / len(raw), (successes + missing) / len(raw)],
        "prior_strength": float(prior_strength(data)),
    }


def check_transfer(past: pd.DataFrame, future: pd.DataFrame) -> dict:
    # Freeze all estimates before accessing later outcomes. A location can
    # reappear across periods, so report a separate score on previously unseen IDs.
    sections = past[["section_key", "barrio_code"]].drop_duplicates()
    estimates = section_estimates(sections, past).set_index("section_key")
    city = float(past.same_24.mean())
    future_ids = ~future.id_local.isin(past.id_local)
    result = {}
    for label, sample in [("all", future), ("unseen_ids", future.loc[future_ids])]:
        keys = sample.section_key
        forecasts = {
            "city": city,
            "raw_section": keys.map(past.groupby("section_key").same_24.mean()).fillna(city),
            "adjusted": keys.map(estimates.expected_survival_24m).fillna(city),
        }
        result[label] = {"n": len(sample), "brier": {
            k: float((sample.same_24 - value).pow(2).mean()) for k, value in forecasts.items()
        }}
    return result


if __name__ == "__main__":
    previous = None
    for period in (*CONTROL_PERIODS, BASE):
        raw, _ = load_cohort(period)
        located = located_cohort(raw)
        report = describe(raw, located)
        report["status_at_first_interruption"] = first_interruption(period, located)
        if previous is not None:
            report["transfer_from_previous"] = check_transfer(previous, located)
        print(json.dumps(report, indent=2, allow_nan=False))
        previous = located
