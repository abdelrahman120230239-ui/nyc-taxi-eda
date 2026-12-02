import pandas as pd
import pytest

from taxi_eda.clean import clean_trips
from taxi_eda.data import PICKUP, DROPOFF


@pytest.fixture
def zones():
    return pd.DataFrame({"LocationID": [1, 2], "Borough": ["Queens", "Manhattan"],
                         "Zone": ["JFK Airport", "Midtown Center"]})


def trip(pickup="2024-04-30 23:50", dropoff="2024-05-01 00:10", **fields):
    return {PICKUP: pd.Timestamp(pickup), DROPOFF: pd.Timestamp(dropoff),
            "PULocationID": 1, "DOLocationID": 2, "trip_distance": 3.,
            "fare_amount": 15., "passenger_count": 1., "RatecodeID": 1.,
            "payment_type": 1, **fields}


def test_ordered_exclusions_and_month_boundary(zones):
    invalid = trip(dropoff="2024-04-30 23:49")
    raw = pd.DataFrame([trip(), trip(), invalid, invalid,
                        trip("2024-05-01 00:00"), trip(dropoff=None)])
    trips, audit = clean_trips(raw, zones)
    assert audit.flagged_raw.to_list() == [2, 1, 1, 2]
    assert audit.excluded_sequentially.to_list() == [2, 1, 1, 1]
    assert len(trips) == 1
    row = trips.iloc[0]
    assert row.duration_min == 20
    assert row.hour == 23
    assert row.weekday == "Tuesday"
    assert row.distance_band == "1–3"
    assert row.PU_group == "Airport"
    assert row.PU_borough == "Queens"


def test_full_record_comparison_uses_unmodeled_fields(zones):
    raw = pd.DataFrame([trip(tip_amount=1), trip(tip_amount=2)])
    trips, audit = clean_trips(raw, zones)
    assert len(trips) == 2
    assert audit.loc["duplicate", "excluded_sequentially"] == 0


def test_flags_are_retained_and_missing_is_distinct(zones):
    raw = pd.DataFrame([
        trip(PULocationID=999, trip_distance=90, fare_amount=205, passenger_count=1.5),
        trip(trip_distance=float("inf"), fare_amount=float("nan"), passenger_count=None),
        trip(trip_distance=0, fare_amount=-1, passenger_count=0),
    ])
    trips, _ = clean_trips(raw, zones)
    assert len(trips) == 3
    assert trips.PU_group.iloc[0] == "Other / unknown"
    assert trips.PU_zone.iloc[0] == "Unmapped"
    assert trips.high_speed.to_list() == [True, False, False]
    assert trips.high_fare.to_list() == [True, False, False]
    assert trips.invalid_passengers.to_list() == [True, False, True]
    assert trips.missing_distance.to_list() == [False, True, False]
    assert trips.missing_fare.to_list() == [False, True, False]
    assert trips.nonpositive_fare.to_list() == [False, False, True]
    assert pd.isna(trips.distance_band.iloc[1])
    assert trips.distance_band.iloc[2] == "0–1"
