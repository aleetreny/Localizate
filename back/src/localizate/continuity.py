"""Comparable annual observations for the two public maps.

The unit is a premise, not a company. We observe status and a broad activity
at annual checks, never an insolvency, tenancy or exact date of closure.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .abt_survival import PLACEHOLDER_ACTIVITY_CODES, _build_activity_lookup, _collapse_activity_lookup_by_raw_code
from .activity_taxonomy import build_macro_activity_taxonomy
from .paths import DATA_DIR
from .section_keys import normalize_section_key_series

BASE = "2024-03"
CONTROL_PERIODS = ("2018-03", "2021-03")
CENSUS = DATA_DIR / "processed" / "censo_geospatial" / "locales"
ACTIVITIES = DATA_DIR / "intermediate" / "censo_snapshots" / "actividades"


def activity_catalog(period: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Freeze the dictionary at baseline. Later labels cannot redefine the cohort."""
    raw = pd.read_csv(ACTIVITIES / f"{period}.csv.gz", usecols=["id_epigrafe", "desc_epigrafe"], dtype="string")
    counts = raw.fillna("").groupby(["id_epigrafe", "desc_epigrafe"]).size().reset_index(name="n")
    counts.columns = ["raw_code", "raw_desc", "n"]
    lookup = _build_activity_lookup(counts, taxonomy="epigrafe", min_numeric=1, max_numeric=None,
                                    placeholder_codes=PLACEHOLDER_ACTIVITY_CODES)
    taxonomy = build_macro_activity_taxonomy(lookup)
    valid = _collapse_activity_lookup_by_raw_code(lookup)
    valid = valid.loc[valid.code_valid, ["raw_code", "clean_code"]]
    codes = valid.merge(taxonomy[["epigrafe_code", "macro_category_code", "macro_category_name"]].drop_duplicates(),
                        left_on="clean_code", right_on="epigrafe_code", validate="many_to_one")
    codes["raw_code"] = codes.raw_code.str.strip().str.replace(r"\.0+$", "", regex=True)
    return codes.drop_duplicates("raw_code").set_index("raw_code"), taxonomy


def snapshot(period: str, catalog: pd.DataFrame) -> pd.DataFrame:
    columns = ["id_local", "id_situacion_local", "id_seccion_censal_local", "id_distrito_local",
               "desc_seccion_censal_local", "h3_cell", "lat_wgs84", "lon_wgs84"]
    frame = pd.read_csv(CENSUS / f"{period}.csv.gz", usecols=columns, low_memory=False)
    frame = frame.dropna(subset=["id_local"]).set_index("id_local", verify_integrity=True)
    activity = pd.read_csv(ACTIVITIES / f"{period}.csv.gz", usecols=["id_local", "id_epigrafe"],
                           dtype={"id_epigrafe": "string"})
    activity["code"] = activity.id_epigrafe.str.strip().str.replace(r"\.0+$", "", regex=True).map(catalog.macro_category_code)
    groups = activity.groupby("id_local")["code"]
    # Unknown or multiple activities make a comparison ambiguous.
    single = groups.nunique(dropna=False).eq(1)
    frame["category_code"] = groups.first().where(single)
    names = catalog.drop_duplicates("macro_category_code").set_index("macro_category_code").macro_category_name
    frame["category_desc"] = frame.category_code.map(names)
    frame["open"] = pd.to_numeric(frame.id_situacion_local, errors="raise").astype("Int64").eq(1)
    district = normalize_section_key_series(frame.id_distrito_local, width=2)
    section = normalize_section_key_series(frame.desc_seccion_censal_local, width=3)
    frame["section_key"] = normalize_section_key_series(frame.id_seccion_censal_local).fillna(district + section)
    return frame


def measure_continuity(start: pd.DataFrame, year_one: pd.DataFrame, year_two: pd.DataFrame) -> pd.DataFrame:
    """Keep unknown outcomes separate. A known first-year exit is absorbing."""
    cohort = start.loc[start.open & start.category_code.notna() & start.category_code.ne("non_priorizable")].copy()
    for months, followup in [(12, year_one), (24, year_two)]:
        later = followup.reindex(cohort.index)
        same = later.category_code.astype("string").eq(cohort.category_code.astype("string"))
        cohort[f"same_{months}"] = later.open.astype("boolean") & same
    cohort["same_24"] &= cohort.same_12
    # Use a common denominator in both views. Missing observations are never successes.
    cohort["observed"] = cohort.same_12.notna() & cohort.same_24.notna()
    return cohort


def load_cohort(period: str = BASE) -> tuple[pd.DataFrame, pd.DataFrame]:
    catalog, taxonomy = activity_catalog(period)
    origin = pd.Period(period, freq="M")
    cohort = measure_continuity(*(snapshot(str(origin + m), catalog) for m in (0, 12, 24)))
    print(f"{period}: {len(cohort):,} initially eligible, {cohort.observed.sum():,} with known outcome")
    return cohort, taxonomy


def located_cohort(cohort: pd.DataFrame) -> pd.DataFrame:
    """Use the same municipal section dictionary as the polygons. Never guess by name."""
    geography = pd.read_csv(DATA_DIR / "processed" / "section_geography.csv", dtype="string",
                            usecols=["section_key", "district_code", "district_name", "barrio_code", "barrio_name"])
    located = cohort.loc[cohort.observed].reset_index().merge(geography, on="section_key", validate="many_to_one")
    if located.empty:
        raise ValueError("No identifiable sections for this cohort")
    for col in ["same_12", "same_24"]:
        located[col] = located[col].astype(int)
    return located


def prior_strength(cohort: pd.DataFrame) -> float:
    """Estimate one effective sample size via excess between-section dispersion.

    For independent binomial groups under a common mean p, the expected
    weighted sum of squares is (groups - 1) p(1-p). The extra component
    estimates the variance of section probabilities, net of sampling noise.
    """
    groups = cohort.groupby("section_key").same_24.agg(["size", "mean"])
    n = groups["size"].astype(float)
    p = float(cohort.same_24.mean())
    variance = p * (1 - p)
    df = len(n) - 1
    denominator = n.sum() - n.pow(2).sum() / n.sum() - df
    excess = (n * (groups["mean"] - p).pow(2)).sum() - df * variance
    if denominator <= 0 or excess <= 0 or variance <= 0:
        return np.inf  # No measurable excess dispersion. Pool completely.
    return max(0.0, float(variance * denominator / excess - 1))


def smooth(successes, counts, mean, strength: float):
    if not np.isfinite(strength):
        return counts * 0 + mean
    return (successes + strength * mean) / (counts + strength)


def mid_percentile(scores: pd.Series) -> pd.Series:
    """Share strictly below plus half the tied observations, including self."""
    return (scores.rank(method="average") - 0.5) / len(scores)


def section_estimates(sections: pd.DataFrame, cohort: pd.DataFrame) -> pd.DataFrame:
    strength = prior_strength(cohort)
    groups = cohort.groupby("section_key")
    stats = groups.agg(n=("id_local", "size"), s12=("same_12", "sum"), s24=("same_24", "sum"))
    out = sections.merge(stats, on="section_key", how="left", validate="one_to_one")
    # When local support is tiny, replace the whole estimate and its denominator together.
    fallback = out.n.fillna(0).lt(5)
    out["continuity_zone"] = np.where(fallback, "barrio", "section")
    by_barrio = cohort.groupby("barrio_code").agg(n=("id_local", "size"), s12=("same_12", "sum"), s24=("same_24", "sum"))
    for field in ["n", "s12", "s24"]:
        out.loc[fallback, field] = out.loc[fallback, "barrio_code"].map(by_barrio[field])
    if out.n.isna().any():
        raise ValueError("Missing continuity reference for a whole barrio")
    out["continuity_support"] = out.n.astype(int)
    for h in (12, 24):
        out[f"expected_survival_{h}m"] = smooth(out[f"s{h}"], out.n, cohort[f"same_{h}"].mean(), strength)
    out["risk_score"] = 1 - out.expected_survival_24m
    out["risk_percentile"] = mid_percentile(out.risk_score)
    return out.drop(columns=["n", "s12", "s24"])


def activity_references(cohort: pd.DataFrame, taxonomy: pd.DataFrame) -> dict[str, list[dict]]:
    """Use the closest sufficiently large group for each category. Never rank unsupported rows."""
    labels = taxonomy[taxonomy.investable].drop_duplicates("macro_category_code").set_index("macro_category_code")
    strength = prior_strength(cohort)
    city = cohort.groupby("category_code")[["same_12", "same_24"]].mean()
    references = {}
    for level, minimum in [("district", 80), ("barrio", 40)]:
        grouped = cohort.groupby([f"{level}_code", "category_code"])
        counts = grouped.agg(n=("id_local", "size"), s12=("same_12", "sum"), s24=("same_24", "sum"))
        for (code, category), row in counts[counts.n >= minimum].iterrows():
            if category not in labels.index:
                continue
            label = labels.loc[category]
            s12 = smooth(row.s12, row.n, city.loc[category, "same_12"], strength)
            s24 = smooth(row.s24, row.n, city.loc[category, "same_24"], strength)
            references.setdefault((level, code), {})[category] = {
                "source_zone": level, "display_label": str(label.macro_category_name),
                "web_supercategory": str(label.web_supercategory), "web_category": str(label.web_category),
                "event_rate": float(1 - row.s24 / row.n), "activity_risk": float(1 - s24),
                "survival_12m": float(s12), "survival_24m": float(s24), "n_locales": int(row.n),
                "confidence_tier": "medium" if row.n >= 80 else "low", "supported_for_stats": True,
                "category_code": category,
            }
    results = {}
    for district, barrio in cohort[["district_code", "barrio_code"]].drop_duplicates().itertuples(index=False):
        candidates = {**references.get(("district", district), {}), **references.get(("barrio", barrio), {})}
        ranked = sorted(candidates.values(), key=lambda x: (x["activity_risk"], -x["n_locales"], x["display_label"]))
        results[barrio] = [dict(item, rank=i) for i, item in enumerate(ranked[:5], start=1)]
    return results


def compute_horizon_metrics(duration: pd.Series, event: pd.Series, *, horizon: float) -> tuple[int, float | None]:
    """Known endpoint fraction. Censoring strictly before H is unknown, an event at H is a failure."""
    time = duration.to_numpy(dtype=float, na_value=np.nan)
    status = event.to_numpy(dtype=float, na_value=np.nan)
    valid = np.isfinite(time) & (time >= 0) & ((status == 0) | (status == 1))
    failed = valid & (status == 1) & (time <= horizon)
    known = valid & ((time >= horizon) | failed)
    n = int(known.sum())
    return n, float((known & ~failed).sum() / n) if n else None
