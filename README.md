# NYC Taxi Trips | Urban Mobility Analytics

![Python](https://img.shields.io/badge/Python-3.12-blue)
![Pandas](https://img.shields.io/badge/Pandas-Data%20Analysis-purple)
![Matplotlib](https://img.shields.io/badge/Matplotlib-Visualization-orange)
![Status](https://img.shields.io/badge/Project-Completed-green)
![Dataset](https://img.shields.io/badge/Dataset-3.5M%20Trips-blue)

## Project Overview

An end-to-end exploratory data analysis (EDA) project analyzing over 3.5 million New York City yellow taxi trips during April 2024.

The project explores urban mobility patterns, pickup activity, trip duration, fare behavior, passenger counts, and geographical distribution to support data-driven transportation decisions.

## Project at a Glance

| Metric | Result |
|---|---:|
| Original Records | 3,514,289 |
| Cleaned Records | 3,513,191 |
| Excluded Records | 1,098 |
| Analysis Period | April 2024 |
| Average Daily Trips | 117,106 |
| Median Base Fare | $13.89 |
| Manhattan Pickups | 89% |
| Data Visualizations | 11 |
| Bootstrap Resamples | 10,000 |

## Business Questions

- When is taxi activity at its highest?
- How does trip volume change between weekdays and weekends?
- Which locations generate the most taxi pickups?
- How does trip distance relate to fare?
- How does trip duration change throughout the day?
- Which borough-to-borough routes are the most common?
- How do data quality issues affect analytical results?

## Analytical Workflow

1. Data Collection
2. Data Profiling & Validation
3. Data Cleaning
4. Feature Engineering
5. Exploratory Data Analysis
6. Statistical Analysis
7. Data Visualization
8. Business Insights & Recommendations

## Data Cleaning & Feature Engineering

- Validated data types and schema.
- Checked missing values and duplicate records.
- Removed invalid trip durations.
- Filtered trips outside the analysis period.
- Identified and flagged operational outliers.
- Calculated trip duration.
- Extracted pickup hour and weekday.
- Created trip distance categories.
- Integrated official NYC taxi zone information.

[View the full data cleaning report](reports/cleaning.md)

## Exploratory Data Analysis

### 01 — Daily Taxi Activity

![Daily Taxi Activity](reports/figures/01_daily.png)

The average recorded taxi activity was approximately 117,106 trips per day.

### 02 — Peak Pickup Hours

![Pickup Heatmap](reports/figures/02_weekday_hour.png)

Thursday at 6 PM recorded the highest average hourly pickup volume, with 10,113 trips.

### 03 — Weekday vs. Weekend

![Weekday Weekend Analysis](reports/figures/03_hour_profiles.png)

Weekday activity peaked at 6 PM, while weekend activity peaked at midnight.

### 04 — Fare Distribution

![Fare Distribution](reports/figures/04_fare_distribution.png)

The median positive base fare was $13.89, while the 95th percentile reached $63.20.

### 05 — Distance vs. Fare

![Distance vs Fare](reports/figures/05_fare_distance.png)

Median base fares increased from $7.20 in the shortest distance category to $70 for trips above 10 miles.

### 06 — Geographical Analysis

![Geographical Analysis](reports/figures/08_geography.png)

Manhattan accounted for approximately 89% of recorded pickups.

### 07 — Borough-to-Borough Flows

![Borough Flows](reports/figures/09_borough_flows.png)

Manhattan-to-Manhattan was the most common borough pair, with approximately 2.94 million trips.

[Explore all 11 visualizations](reports/figures)

## Statistical Analysis

Bootstrap resampling was used to estimate uncertainty in weekday and weekend comparisons.

- 10,000 bootstrap resamples.
- 95% confidence intervals.
- Date-level comparisons.
- Outlier sensitivity analysis.

The estimated weekday-weekend difference was 466 daily trips. However, the confidence interval included zero, indicating substantial uncertainty about the direction of the difference.

## Key Business Insights

| Finding | Potential Business Application |
|---|---|
| Thursday at 6 PM is the highest-volume slot | Prioritize dispatch monitoring |
| Manhattan generates 89% of pickups | Review fleet allocation |
| Weekend activity peaks at midnight | Evaluate nighttime taxi availability |
| Airport pickups have a median duration of 34.5 minutes | Plan airport operations separately |
| Fare medians remain similar after excluding flagged records | Improve confidence in typical fare estimates |

## Tools & Technologies

- Python
- Pandas
- NumPy
- Matplotlib
- PyArrow
- Jupyter Notebook
- Pytest
- Git & GitHub

## Project Structure

    nyc-taxi-eda/
    ├── notebooks/
    │   └── nyc_taxi_eda.ipynb
    ├── reports/
    │   ├── figures/
    │   ├── tables/
    │   ├── cleaning.md
    │   └── insights.md
    ├── taxi_eda/
    │   ├── data.py
    │   ├── clean.py
    │   ├── analysis.py
    │   ├── plots.py
    │   └── run.py
    ├── tests/
    ├── requirements.txt
    └── README.md

## Explore the Project

- [View the Executed Jupyter Notebook](notebooks/nyc_taxi_eda.ipynb)
- [View Business Insights](reports/insights.md)
- [View Data Cleaning Report](reports/cleaning.md)
- [View Analysis Tables](reports/tables)
- [View All Visualizations](reports/figures)
- [View Run Metadata](reports/run_metadata.json)

## How to Run

    pip install -r requirements.txt
    python -m pytest -q
    python -m taxi_eda.run

The pipeline automatically downloads and caches the official source data.

## Limitations

- The analysis covers only one month.
- Recorded trips represent completed taxi activity, not unmet demand.
- Weather, holidays, and special events may affect observed patterns.
- The findings describe associations rather than causal relationships.

## Data Source

Official NYC Taxi & Limousine Commission (TLC).

[NYC TLC Trip Record Data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page)

## Author

**Abdelrahman Fathi**

Industrial & Manufacturing Engineering Student

Interested in Data Analytics, Data Science, Operations Research, and Supply Chain Analytics.

---

Turning raw data into actionable business insights.
