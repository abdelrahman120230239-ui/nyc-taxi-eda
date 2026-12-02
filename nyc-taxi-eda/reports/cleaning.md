# Data cleaning and quality report

## Reconciliation

The input contained 3,514,289 rows across 19 fields.
The ordered exclusion rules removed 1,098 rows and retained 3,513,191.
Raw flags can overlap. Exclusion counts assign each row to its first matching rule.

- duplicate: 0 flagged, 0 excluded
- missing timestamp: 0 flagged, 0 excluded
- pickup outside period: 9 flagged, 9 excluded
- nonpositive duration: 1,089 flagged, 1,089 excluded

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

- `passenger_count` has 408,576 missing values (11.63%).
- `RatecodeID` has 408,576 missing values (11.63%).
- `store_and_fwd_flag` has 408,576 missing values (11.63%).
- `congestion_surcharge` has 408,576 missing values (11.63%).
- `Airport_fee` has 408,576 missing values (11.63%).

## Outlier investigation

Flags are inclusive across the same row. Distance at or below 0 miles, distance above
50 miles, duration above 120 minutes, fare at or below $0, fare above $200, implied
speed above 80 mph, nonfinite fare or distance, and passenger counts outside integer
1–6 are inspected in [outliers.csv](tables/outliers.csv).
Speed uses reported meter distance divided by timestamp-derived duration.

- 1,160 high-fare trips had a median of 41.88 miles and
  66.4 minutes, with 66.3% touching an
  airport zone. Airport endpoints offer context for some expensive trips.
- 1,140 high-speed records had a median distance of 2.90
  miles and duration of 0.27 minutes. 25.4%
  also triggered another flag. Short durations and reporting errors can inflate implied speed.
- 3,366 trips above 120 minutes had a median of 963.4
  minutes and covered a median of 4.96 reported miles. The combination
  warrants timestamp validation before using these records to estimate drive times.
- 58,798 nonpositive fares had 45.1%
  recorded as dispute or void (payment codes 4 or 6). Remaining records may reflect
  other adjustments or reporting issues. The data cannot establish each record's cause.

Time-eligible flagged records stay in volume and duration summaries. Fare comparisons
use finite positive base fares. Distance-band summaries use finite nonnegative distances,
with zero in the first band. The all-flags-clear sensitivity is diagnostic and can
also change the mix of passenger reporting and trip types.

## Memory and limitations

The raw Pandas frame occupied 599.8 MiB and the feature frame
occupied 201.1 MiB, measured using deep memory usage. These
are individual frame sizes. Full-row duplicate detection and feature construction
temporarily hold additional arrays. Arrow reads a single compressed Parquet month and
converts with per-column blocks. The main pipeline retains a narrow feature frame,
uses uint8 hours, float32 duration, categorical labels and Boolean flags, then frees
the raw frame before analysis. Monetary values retain original precision.

Zone lookup matches are exact, preserving unknown and outside-city geography in
an explicit group. JFK, LaGuardia and Newark come from lookup zone names.
Unmapped endpoints affected 0 pickups and
0 drop-offs. TLC records use provider-supplied fields and can contain miscoding or omissions.
Zone labels cannot recover street-level trajectories. Reported passenger counts do
not establish actual occupancy, and base fares cannot be interpreted as total revenue.
