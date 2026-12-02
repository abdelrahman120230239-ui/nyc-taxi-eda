# NYC Taxi: Urban Mobility Data Exploration

This project examines when and where completed yellow taxi trips were recorded in New York City and how fare, duration and reported occupancy vary across those trips. The study uses pickups from **April 1–30, 2024**, in New York local time. One full month covers 30 dates and multiple weekday cycles with a 56.4 MiB Parquet download and no daylight-saving clock change inside the study period.

**Results.** The pipeline retained 3,513,191 trips. Thursday at 18:00 had the highest average pickup volume per observed weekday and hour, at 10,113. The median positive base fare was $13.89. The weekday-minus-weekend mean difference in daily volume was 466 trips, with a 95% date-bootstrap interval spanning −10,404 to 11,249. The interval shows substantial uncertainty around the direction of the difference.

[Business insights](reports/insights.md) · [Data cleaning report](reports/cleaning.md) · [Executed notebook](notebooks/nyc_taxi_eda.ipynb) · [Summary tables](reports/tables) · [Run metadata](reports/run_metadata.json)

## Analysis plan

1. How does recorded yellow taxi volume vary across April dates?
2. Which weekday and hour combinations have the highest volume per observed date?
3. How do weekday and weekend pickup profiles differ?
4. How is positive base fare distributed, including its upper tail?
5. How does median positive base fare vary across distance bands?
6. How does trip duration vary by pickup hour?
7. What passenger counts are recorded, and how often are counts missing or invalid?
8. How do pickup volume, median duration and median fare vary by pickup geography?
9. Which borough-to-borough flows account for the most recorded trips?
10. What distinguishes flagged trips, and how sensitive are fare medians to their inclusion?

## Methodology

The pipeline validates the required Arrow types and profiles field-level missing values before full-row duplicate detection. It excludes duplicate records after the first, missing timestamps, pickups outside April, and nonpositive durations, in that order. A trip that starts in April and ends in May remains eligible. Features include duration, local pickup hour and weekday, distance bands, and pickup and drop-off groups from the official zone lookup.

Time-eligible outliers stay available for exploration. The fare cohort uses finite positive base fares. The banded fare analysis additionally requires finite nonnegative distances. Distance bins are 0–1, (1, 3], (3, 5], (5, 10] and (10, ∞) miles. The quality report documents limits, overlapping flags, and comparisons with unflagged records. Airport codes are grouped by zone name for pickup summaries and by lookup borough for flow analysis.

Weekday-by-hour volumes are averaged over the number of dates with that weekday. Comparisons use the mean of daily counts or the mean of daily positive-fare medians. A seeded NumPy bootstrap resamples dates separately within weekday and weekend groups for 10,000 draws. The resulting percentile intervals assume exchangeable dates within each group. Month-specific events, traffic, and trip mix can shape the observed associations. No causal effects are estimated.

## Figure previews

![Heatmap of mean pickups by weekday and local pickup hour](reports/figures/02_weekday_hour.png)

![Matrix of trip counts between pickup and drop-off boroughs](reports/figures/09_borough_flows.png)

[All 11 figures](reports/figures)

## Reproduce locally

Use Python 3.12. The tested version was Python 3.12.14. An 8 GB RAM laptop should have room for the full-row duplicate check and the temporary arrays used in cleaning. The raw Pandas frame was approximately 600 MiB and the feature frame approximately 201 MiB. A fresh Linux run took 47 seconds including downloads and peaked at 1,698 MiB RSS. The inputs are fetched on first run and cached locally. URLs, file sizes and SHA-256 hashes from the reference run are recorded in the run metadata for comparison if TLC republishes a file.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q
python -m taxi_eda.run
jupyter nbconvert --to notebook --execute --inplace notebooks/nyc_taxi_eda.ipynb
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`. The notebook runs the shared pipeline and embeds the resulting plots. The CLI accepts optional `--data` and `--reports` paths.

```text
taxi_eda/
  data.py          TLC download, input fingerprints, schema checks
  clean.py         Profiling, exclusions, features, outlier summaries
  analysis.py      Aggregations, comparisons, sensitivity analysis
  plots.py         Matplotlib figures
  run.py           CLI and rendered Markdown reports
notebooks/         Executed portfolio walkthrough
tests/             Cleaning regression tests
reports/           Figures, CSV tables, reports and run metadata
data/raw/          Local cache created on first run
```

## Official data

- [NYC Taxi & Limousine Commission trip record data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page)
- [April 2024 yellow taxi Parquet](https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2024-04.parquet)
- [TLC taxi zone lookup CSV](https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv)
