"""Execute the complete analysis with python -m taxi_eda.run."""
import argparse
import json
from pathlib import Path

from .analysis import build_tables, comparisons, fare_cohort, fare_sensitivity
from .clean import MIB, clean_trips, missing_profile, outlier_profile
from .data import ROOT, fetch, load
from .plots import render


def run(data, reports):
    fetch(data)
    raw, zones, schema, manifest = load(data)
    columns = missing_profile(raw, schema)
    trips, audit = clean_trips(raw, zones)
    memory = {"raw_mib": raw.memory_usage(deep=True).sum() / MIB,
              "retained_mib": trips.memory_usage(deep=True).sum() / MIB,
              "raw_rows": int(len(raw)), "retained_rows": int(len(trips))}
    assert len(raw) == len(trips) + audit.excluded_sequentially.sum()
    del raw
    flags = outlier_profile(trips)
    tables = build_tables(trips)
    intervals = comparisons(trips, tables)
    sensitivity = fare_sensitivity(trips)
    table_dir = reports / "tables"
    table_dir.mkdir(parents=True, exist_ok=True)
    for name, table in {**tables, "column_profile": columns, "cleaning_audit": audit,
                        "outliers": flags, "fare_sensitivity": sensitivity}.items():
        table.to_csv(table_dir / f"{name}.csv", float_format="%.6f")
    (reports / "run_metadata.json").write_text(
        json.dumps({"sources": manifest, "memory": memory, "comparisons": intervals},
                   indent=2) + "\n", encoding="utf-8")
    render(trips, tables, flags, reports / "figures")
    write_reports(reports, trips, tables, columns, audit, flags, sensitivity, memory, intervals)
    return tables, intervals


def write_reports(reports, trips, tables, columns, audit, flags, sensitivity, memory, intervals):
    daily = tables["daily"]
    heat = tables["weekday_hour"]
    day, hour = heat.stack().idxmax()
    hourly = tables["hour_profiles"]
    fares = fare_cohort(trips).fare_amount
    geo = tables["pickup_groups"]
    flows = tables["borough_flows"]
    origin, destination = flows.stack().idxmax()
    counts = tables["passengers"]
    duration = tables["duration_hour"][.5]
    bands = tables["fare_distance"]
    missing = columns.loc[columns.missing.gt(0), "missing"]
    excluded = int(audit.excluded_sequentially.sum())
    trip_ci = intervals["daily trips"]
    fare_ci = intervals["daily median base fare ($)"]
    (reports / "insights.md").write_text(f"""# April 2024 business insights

Scope covers {len(trips):,} eligible yellow taxi records with April 2024 pickup dates.
Times are New York local. Dollar amounts refer to TLC base fare, excluding the additional
fields for tips, tolls and surcharges.

1. **Daily demand proxy.** Recorded pickups averaged {daily.mean():,.0f} per day, ranging from
   {daily.min():,} on {daily.idxmin():%b %d} to {daily.max():,} on {daily.idxmax():%b %d}.
2. **Highest-volume slot.** {day} at {hour:02d}:00 averaged {heat.loc[day, hour]:,.0f} pickups
   per observed {day}. This slot is a candidate for dispatch monitoring.
3. **Weekday and weekend profiles.** The weekday profile peaked at {hourly[False].idxmax():02d}:00
   and the weekend profile at {hourly[True].idxmax():02d}:00. The weekday-minus-weekend mean
   difference was {trip_ci['estimate']:,.0f} pickups per date
   (95% date-bootstrap interval {trip_ci['low']:,.0f} to {trip_ci['high']:,.0f}).
4. **Fare distribution.** Positive base fares had a median of ${fares.median():.2f} and
   95th percentile of ${fares.quantile(.95):.2f}. The difference in average date-level
   median fare was ${fare_ci['estimate']:.2f} for weekday minus weekend
   (95% date-bootstrap interval in dollars {fare_ci['low']:.2f} to {fare_ci['high']:.2f}).
5. **Distance and fare.** Median base fares were ${bands['median'].iloc[0]:.2f} in the
   shortest band and ${bands['median'].iloc[-1]:.2f} above 10 miles. Distance, rate codes,
   geography and pickup time can vary together.
6. **Duration.** The hourly median ranged from {duration.min():.1f} minutes at
   {duration.idxmin():02d}:00 to {duration.max():.1f} minutes at {duration.idxmax():02d}:00.
7. **Passenger counts.** One passenger was recorded on {counts['1']:,} trips.
   {counts['Missing']:,} were missing and {counts['Invalid']:,} fell outside integer counts 1–6.
   Use these coverage figures before estimating occupancy.
8. **Pickup geography.** Manhattan accounted for {geo.loc['Manhattan', 'trips']/len(trips):.1%}
   of pickups. Airport pickup median duration was {geo.loc['Airport', 'median_minutes']:.1f}
   minutes and median positive fare was ${geo.loc['Airport', 'median_fare']:.2f}.
9. **Flows.** {origin} to {destination} was the largest borough pair with
   {flows.loc[origin, destination]:,} trips. Airport zones remain in their lookup boroughs
   for this comparison, with non-NYC boroughs folded into the unknown group.
10. **Fare sensitivity.** The positive-fare median was ${sensitivity.iloc[0]['median']:.2f}
    with all operational flags retained and ${sensitivity.iloc[1]['median']:.2f}
    among rows with no operational flags. The 95th percentile moved from
    ${sensitivity.iloc[0]['p95']:.2f} to ${sensitivity.iloc[1]['p95']:.2f}.

The bootstrap uses 10,000 independent within-group resamples of April dates, with
{trip_ci['weekday_dates']} weekdays and {trip_ci['weekend_dates']} weekend dates. Dates
are weighted equally. Intervals describe variability under an exchangeable-date assumption.
Serial dependence, holidays, weather and special events can weaken that assumption, and
one month limits generalization. These comparisons are observational associations.
Trip counts reflect completed reported yellow taxi activity and cannot measure unmet demand.
""", encoding="utf-8")
    audit_lines = "\n".join(f"- {reason.replace('_', ' ')}: {row.flagged_raw:,} flagged, "
                            f"{row.excluded_sequentially:,} excluded"
                            for reason, row in audit.iterrows())
    missing_lines = "\n".join(f"- `{name}` has {count:,} missing values ({columns.loc[name, 'missing_pct']:.2f}%)."
                               for name, count in missing.items())
    high = flags.loc["high_fare"]
    speed = flags.loc["high_speed"]
    long = flags.loc["long_duration"]
    nonpositive = flags.loc["nonpositive_fare"]
    (reports / "cleaning.md").write_text(f"""# Data cleaning and quality report

## Reconciliation

The input contained {memory['raw_rows']:,} rows across {len(columns)} fields.
The ordered exclusion rules removed {excluded:,} rows and retained {len(trips):,}.
Raw flags can overlap. Exclusion counts assign each row to its first matching rule.

{audit_lines}

Full-row duplicates use every stored trip field. TLC supplies no unique trip identifier,
so identical records remain ambiguous and near-duplicates are left intact. Valid April
pickups can end after midnight or after the April boundary. No timestamp imputation was applied.

## Schema and missingness

Required timestamps passed timezone-naive Arrow timestamp checks, and required
numerical fields passed integer or floating Arrow checks. Pandas may represent nullable
integer-valued source fields as floats. The pipeline checks passenger count integrality
before analysis and preserves missing counts as an explicit category in the report.
Full Arrow/Pandas types and null counts are in [column_profile.csv](tables/column_profile.csv).
All fields with nonzero null counts are listed below.

{missing_lines}

## Outlier investigation

Flags are inclusive across the same row. Distance at or below 0 miles, distance above
50 miles, duration above 120 minutes, fare at or below $0, fare above $200, implied
speed above 80 mph, nonfinite fare or distance, and passenger counts outside integer
1–6 are inspected in [outliers.csv](tables/outliers.csv).
Speed uses reported meter distance divided by timestamp-derived duration.

- {int(high.rows):,} high-fare trips had a median of {high.median_miles:.2f} miles and
  {high.median_minutes:.1f} minutes, with {high.airport_endpoint_pct:.1f}% touching an
  airport zone. Airport endpoints offer context for some expensive trips.
- {int(speed.rows):,} high-speed records had a median distance of {speed.median_miles:.2f}
  miles and duration of {speed.median_minutes:.2f} minutes. {speed.overlapping_flags_pct:.1f}%
  also triggered another flag. Short durations and reporting errors can inflate implied speed.
- {int(long.rows):,} trips above 120 minutes had a median of {long.median_minutes:.1f}
  minutes and covered a median of {long.median_miles:.2f} reported miles. The combination
  warrants timestamp validation before using these records to estimate drive times.
- {int(nonpositive.rows):,} nonpositive fares had {nonpositive.dispute_or_void_pct:.1f}%
  recorded as dispute or void (payment codes 4 or 6). Remaining records may reflect
  other adjustments or reporting issues. The data cannot establish each record's cause.

Time-eligible flagged records stay in volume and duration summaries. Fare comparisons
use finite positive base fares. Distance-band summaries use finite nonnegative distances,
with zero in the first band. The all-flags-clear sensitivity is diagnostic and can
also change the mix of passenger reporting and trip types.

## Memory and limitations

The raw Pandas frame occupied {memory['raw_mib']:.1f} MiB and the feature frame
occupied {memory['retained_mib']:.1f} MiB, measured using deep memory usage. These
are individual frame sizes. Full-row duplicate detection and feature construction
temporarily hold additional arrays. Arrow reads a single compressed Parquet month and
converts with per-column blocks. The main pipeline retains a narrow feature frame,
uses uint8 hours, float32 duration, categorical labels and Boolean flags, then frees
the raw frame before analysis. Monetary values retain original precision.

Zone lookup matches are exact, preserving unknown and outside-city geography in
an explicit group. JFK, LaGuardia and Newark come from lookup zone names.
Unmapped endpoints affected {trips.PU_zone.eq("Unmapped").sum():,} pickups and
{trips.DO_zone.eq("Unmapped").sum():,} drop-offs. TLC records use provider-supplied fields and can contain miscoding or omissions.
Zone labels cannot recover street-level trajectories. Reported passenger counts do
not establish actual occupancy, and base fares cannot be interpreted as total revenue.
""", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=ROOT / "data" / "raw")
    parser.add_argument("--reports", type=Path, default=ROOT / "reports")
    args = parser.parse_args()
    run(args.data, args.reports)


if __name__ == "__main__":
    main()
