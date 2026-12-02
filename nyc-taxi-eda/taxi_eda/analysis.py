"""Descriptive aggregations and calendar-block bootstrap comparisons."""
import numpy as np
import pandas as pd

from .clean import DAYS, FLAGS
from .data import START, END

QUESTIONS = [
    "How does recorded yellow taxi volume vary across April dates?",
    "Which weekday and hour combinations have the highest volume per observed date?",
    "How do weekday and weekend pickup profiles differ?",
    "How is positive base fare distributed, including its upper tail?",
    "How does median positive base fare vary across distance bands?",
    "How does trip duration vary by pickup hour?",
    "What passenger counts are recorded, and how often are counts missing or invalid?",
    "How do pickup volume, median duration and median fare vary by pickup geography?",
    "Which borough-to-borough flows account for the most recorded trips?",
    "What distinguishes flagged trips, and how sensitive are fare medians to their inclusion?",
]


def fare_cohort(trips):
    return trips.loc[~trips.missing_fare & ~trips.nonpositive_fare]


def build_tables(trips):
    fares = fare_cohort(trips)
    dates = pd.date_range(START, END, freq="D", inclusive="left", name="date")
    daily = trips.groupby("date").size().reindex(dates, fill_value=0).rename("trips")
    by_date_hour = trips.groupby(["date", "hour"]).size().unstack(fill_value=0)
    by_date_hour = by_date_hour.reindex(index=dates, columns=range(24), fill_value=0)
    heat = by_date_hour.groupby(by_date_hour.index.day_name()).mean().reindex(DAYS)
    profiles = by_date_hour.groupby(by_date_hour.index.dayofweek >= 5).mean().T
    duration = trips.groupby("hour").duration_min.quantile([.25, .5, .75]).unstack()
    bands = fares.groupby("distance_band", observed=True).fare_amount.agg(["size", "median"])

    passengers = trips.passenger_count.astype("float64").mask(trips.invalid_passengers).astype("Int64")
    passenger_labels = passengers.astype("string").fillna("Missing").mask(trips.invalid_passengers, "Invalid")
    passenger_counts = passenger_labels.value_counts().reindex([str(i) for i in range(1, 7)] +
                                                              ["Missing", "Invalid"], fill_value=0)
    geo = trips.groupby("PU_group", observed=True).duration_min.agg(trips="size", median_minutes="median")
    geo["median_fare"] = fares.groupby("PU_group", observed=True).fare_amount.median()
    flows = pd.crosstab(trips.PU_borough, trips.DO_borough)
    return {"daily": daily, "weekday_hour": heat, "hour_profiles": profiles,
            "duration_hour": duration, "fare_distance": bands, "passengers": passenger_counts,
            "pickup_groups": geo, "borough_flows": flows}


def bootstrap_difference(left, right, seed=42, iterations=10000):
    """Difference in mean date-level metrics, resampling dates within each group."""
    rng = np.random.default_rng(seed)
    left, right = np.asarray(left), np.asarray(right)
    if min(len(left), len(right)) < 2:
        raise ValueError("A bootstrap comparison requires at least two dates per group")
    draws_left = rng.choice(left, (iterations, len(left)), replace=True).mean(axis=1)
    draws_right = rng.choice(right, (iterations, len(right)), replace=True).mean(axis=1)
    low, high = np.quantile(draws_left - draws_right, [.025, .975])
    return {"estimate": left.mean() - right.mean(), "low": low, "high": high,
            "weekday_dates": len(left), "weekend_dates": len(right)}


def comparisons(trips, tables):
    daily = tables["daily"]
    weekday = daily.index.dayofweek < 5
    medians = fare_cohort(trips).groupby("date").fare_amount.median()
    weekday_fare = medians.index.dayofweek < 5
    return {
        "daily trips": bootstrap_difference(daily[weekday], daily[~weekday]),
        "daily median base fare ($)": bootstrap_difference(medians[weekday_fare], medians[~weekday_fare]),
    }


def fare_sensitivity(trips):
    fares = fare_cohort(trips)
    flags_clear = ~fares[FLAGS].any(axis=1)
    measures = {"All positive fares": fares, "No operational flags": fares.loc[flags_clear]}
    return pd.DataFrame({name: {"rows": len(frame), "median": frame.fare_amount.median(),
                                "p95": frame.fare_amount.quantile(.95)}
                         for name, frame in measures.items()}).T
