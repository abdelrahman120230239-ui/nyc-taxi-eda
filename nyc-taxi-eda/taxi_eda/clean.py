"""Audit, exclude only unusable time records and full-row duplicates, then flag anomalies."""
import numpy as np
import pandas as pd

from .data import START, END, PICKUP, DROPOFF, NUMBERS

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
BOROUGHS = {"Manhattan", "Queens", "Brooklyn", "Bronx", "Staten Island"}
AIRPORTS = {"JFK Airport", "LaGuardia Airport", "Newark Airport"}
MIB = 1024**2


def missing_profile(raw, schema):
    counts = raw.isna().sum()
    return pd.DataFrame({
        "arrow_type": [str(schema.field(name).type) for name in raw],
        "pandas_type": raw.dtypes.astype(str),
        "missing": counts,
        "missing_pct": 100 * counts / len(raw),
    }).rename_axis("column")


def clean_trips(raw, zones):
    duplicate = raw.duplicated(keep="first")
    missing_time = raw[[PICKUP, DROPOFF]].isna().any(axis=1)
    outside = raw[PICKUP].notna() & ~raw[PICKUP].between(START, END, inclusive="left")
    nonpositive = raw[DROPOFF].le(raw[PICKUP])
    eligibility = pd.Series(
        np.select([duplicate, missing_time, outside, nonpositive],
                  ["duplicate", "missing_timestamp", "pickup_outside_period",
                   "nonpositive_duration"], default="retained"), index=raw.index)
    audit = pd.DataFrame({
        "flagged_raw": [int(mask.sum()) for mask in (duplicate, missing_time, outside, nonpositive)],
        "excluded_sequentially": [int(eligibility.eq(reason).sum()) for reason in
                                  ("duplicate", "missing_timestamp", "pickup_outside_period",
                                   "nonpositive_duration")],
    }, index=["duplicate", "missing_timestamp", "pickup_outside_period", "nonpositive_duration"])
    trips = raw.loc[eligibility.eq("retained"), [PICKUP, DROPOFF, *NUMBERS]].copy()
    pickup = trips.pop(PICKUP)
    trips["duration_min"] = ((trips.pop(DROPOFF) - pickup).dt.total_seconds() / 60).astype("float32")
    trips["date"] = pickup.dt.normalize()
    trips["hour"] = pickup.dt.hour.astype("uint8")
    trips["weekday"] = pd.Categorical.from_codes(pickup.dt.dayofweek, DAYS, ordered=True)
    trips["weekend"] = pickup.dt.dayofweek.ge(5)

    lookup = zones.set_index("LocationID")
    for direction in ("PU", "DO"):
        ids = trips.pop(direction + "LocationID")
        borough = ids.map(lookup.Borough).where(lambda values: values.isin(BOROUGHS), "Other / unknown")
        zone = ids.map(lookup.Zone)
        trips[direction + "_borough"] = borough.astype("category")
        trips[direction + "_zone"] = zone.where(zone.notna(), "Unmapped").astype("category")
        trips[direction + "_group"] = borough.mask(zone.isin(AIRPORTS), "Airport").astype("category")

    distance = trips.trip_distance
    fare = trips.fare_amount
    count = trips.passenger_count
    trips["distance_band"] = pd.cut(distance.where(np.isfinite(distance)),
                                    [0, 1, 3, 5, 10, np.inf],
                                    labels=["0–1", "1–3", "3–5", "5–10", "10+"],
                                    include_lowest=True)
    trips["nonpositive_distance"] = np.isfinite(distance) & distance.le(0)
    trips["long_distance"] = np.isfinite(distance) & distance.gt(50)
    trips["long_duration"] = trips.duration_min.gt(120)
    trips["nonpositive_fare"] = np.isfinite(fare) & fare.le(0)
    trips["high_fare"] = np.isfinite(fare) & fare.gt(200)
    trips["high_speed"] = distance.div(trips.duration_min).mul(60).gt(80) & np.isfinite(distance)
    trips["missing_distance"] = ~np.isfinite(distance)
    trips["missing_fare"] = ~np.isfinite(fare)
    trips["invalid_passengers"] = count.notna() & (~count.between(1, 6) | count.mod(1).ne(0))
    for name in ("RatecodeID", "payment_type", "passenger_count"):
        trips[name] = trips[name].astype("category")
    return trips, audit


FLAGS = ["nonpositive_distance", "long_distance", "long_duration", "nonpositive_fare",
         "high_fare", "high_speed", "missing_distance", "missing_fare", "invalid_passengers"]


def outlier_profile(trips):
    """Compare operational flags with the remaining rows, preserving flag overlaps."""
    rows = []
    for flag in FLAGS:
        flagged = trips.loc[trips[flag]]
        remaining = trips.loc[~trips[flag], "fare_amount"]
        rows.append({
            "flag": flag, "rows": len(flagged), "share_pct": 100 * len(flagged) / len(trips),
            "median_miles": flagged.trip_distance.median() if len(flagged) else np.nan,
            "median_minutes": flagged.duration_min.median() if len(flagged) else np.nan,
            "median_fare": flagged.fare_amount.median() if len(flagged) else np.nan,
            "remaining_median_fare": remaining.median(),
            "airport_endpoint_pct": 100 * (flagged.PU_group.eq("Airport") |
                                          flagged.DO_group.eq("Airport")).mean(),
            "dispute_or_void_pct": 100 * flagged.payment_type.isin([4, 6]).mean(),
            "overlapping_flags_pct": 100 * flagged[FLAGS].sum(axis=1).gt(1).mean(),
        })
    return pd.DataFrame(rows).set_index("flag")
