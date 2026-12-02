"""Publication-ready figures derived from the shared analysis tables."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import StrMethodFormatter
import numpy as np

from .analysis import fare_cohort

BLUE, GREEN, ORANGE = "#245d87", "#167a71", "#b85825"


def render(trips, tables, flags, folder):
    folder.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False,
                         "axes.titleweight": "bold", "font.size": 10,
                         "axes.labelcolor": "#26384a", "text.color": "#172c3e"})

    def chart(name, title, xlabel, ylabel):
        fig, ax = plt.subplots(figsize=(8.4, 4.5), layout="constrained")
        ax.set(title=title, xlabel=xlabel, ylabel=ylabel)
        figures.append((name, fig))
        return fig, ax

    figures = []
    daily = tables["daily"]
    fig, ax = chart("01_daily", "Recorded trips by pickup date", "April 2024", "Trips")
    ax.plot(daily.index, daily, color=BLUE, marker="o", ms=3)
    weekend = daily[daily.index.dayofweek >= 5]
    ax.scatter(weekend.index, weekend, color=ORANGE, label="Weekend", zorder=3)
    ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    ax.legend(frameon=False)
    fig.autofmt_xdate()

    heat = tables["weekday_hour"]
    fig, ax = chart("02_weekday_hour", "Mean pickup volume by weekday and hour", "Local hour", "")
    image = ax.imshow(heat, aspect="auto", cmap="Blues")
    ax.set(yticks=range(len(heat)), yticklabels=heat.index, xticks=range(0, 24, 2))
    fig.colorbar(image, ax=ax, label="Trips per observed date")

    _, ax = chart("03_hour_profiles", "Pickup profiles on weekdays and weekends",
                  "Local hour", "Mean trips per date")
    for group, label, color in [(False, "Weekday", BLUE), (True, "Weekend", ORANGE)]:
        ax.plot(tables["hour_profiles"][group], label=label, color=color, lw=2)
    ax.set_xticks(range(0, 24, 2))
    ax.legend(frameon=False)

    fares = fare_cohort(trips).fare_amount
    fig, ax = chart("04_fare_distribution", "Positive base fare distribution and upper tail",
                    "Base fare ($, log scale)", "Trips per log-spaced bin")
    ax.hist(fares, bins=np.geomspace(fares.min(), fares.max(), 86), color=BLUE)
    ax.set(xscale="log", yscale="log")
    ax.axvline(fares.median(), color=ORANGE, label=f"Median ${fares.median():.2f}")
    ax.legend(frameon=False)

    bands = tables["fare_distance"]
    _, ax = chart("05_fare_distance", "Median positive base fare rises across distance bands",
                  "Recorded trip distance (miles)", "Median base fare ($)")
    ax.bar(bands.index, bands["median"], color=GREEN)

    duration = tables["duration_hour"]
    _, ax = chart("06_duration_hour", "Trip duration by pickup hour",
                  "Local hour", "Duration (minutes)")
    ax.fill_between(duration.index, duration[.25], duration[.75], alpha=.22,
                    color=BLUE, label="25th–75th percentile")
    ax.plot(duration.index, duration[.5], color=BLUE, label="Median")
    ax.set_xticks(range(0, 24, 2))
    ax.legend(frameon=False)

    counts = tables["passengers"]
    _, ax = chart("07_passengers", "Recorded passenger counts", "Passenger count", "Trips")
    ax.bar(counts.index, counts, color=[BLUE] * 6 + [ORANGE] * 2)
    ax.set_yscale("log")

    geo = tables["pickup_groups"].sort_values("trips")
    _, ax = chart("08_geography", "Recorded trips by pickup group", "Trips (log scale)", "")
    ax.barh(geo.index, geo.trips, color=GREEN)
    ax.set_xscale("log")

    flows = tables["borough_flows"]
    fig, ax = chart("09_borough_flows", "Pickup-to-drop-off borough flows",
                    "Drop-off borough", "Pickup borough")
    image = ax.imshow(np.log10(1 + flows), cmap="Blues")
    ax.set(yticks=range(len(flows)), yticklabels=flows.index,
           xticks=range(len(flows.columns)),
           xticklabels=flows.columns)
    plt.setp(ax.get_xticklabels(), rotation=25, ha="right")
    for i, row in enumerate(flows.to_numpy()):
        for j, count in enumerate(row):
            ax.text(j, i, f"{count:,}", ha="center", va="center", fontsize=7,
                    color="white" if count > 40000 else "#172c3e")
    fig.colorbar(image, ax=ax, label="log₁₀(1 + trips)")

    nonempty = flags.loc[flags.rows.gt(0)].sort_values("rows")
    _, ax = chart("10_outlier_flags", "Quality and outlier flags among retained trips",
                  "Flagged trips (log scale, overlapping flags)", "")
    ax.barh(nonempty.index.str.replace("_", " "), nonempty.rows, color=ORANGE)
    ax.set_xscale("log")

    _, ax = chart("11_geography_duration_fare", "Median duration and fare by pickup group",
                  "Median duration (minutes)", "Median positive base fare ($)")
    ax.scatter(geo.median_minutes, geo.median_fare, color=GREEN)
    for group, row in geo.iterrows():
        ax.annotate(group, (row.median_minutes, row.median_fare),
                    xytext=(4, 4), textcoords="offset points", fontsize=8)
    ax.margins(x=.2, y=.15)

    for name, fig in figures:
        fig.savefig(folder / f"{name}.png", dpi=145, facecolor="white")
        plt.close(fig)
