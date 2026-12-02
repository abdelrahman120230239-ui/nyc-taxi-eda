# April 2024 business insights

Scope covers 3,513,191 eligible yellow taxi records with April 2024 pickup dates.
Times are New York local. Dollar amounts refer to TLC base fare, excluding the additional
fields for tips, tolls and surcharges.

1. **Daily demand proxy.** Recorded pickups averaged 117,106 per day, ranging from
   90,364 on Apr 22 to 142,592 on Apr 11.
2. **Highest-volume slot.** Thursday at 18:00 averaged 10,113 pickups
   per observed Thursday. This slot is a candidate for dispatch monitoring.
3. **Weekday and weekend profiles.** The weekday profile peaked at 18:00
   and the weekend profile at 00:00. The weekday-minus-weekend mean
   difference was 466 pickups per date
   (95% date-bootstrap interval -10,404 to 11,249).
4. **Fare distribution.** Positive base fares had a median of $13.89 and
   95th percentile of $63.20. The difference in average date-level
   median fare was $0.04 for weekday minus weekend
   (95% date-bootstrap interval in dollars -0.25 to 0.32).
5. **Distance and fare.** Median base fares were $7.20 in the
   shortest band and $70.00 above 10 miles. Distance, rate codes,
   geography and pickup time can vary together.
6. **Duration.** The hourly median ranged from 10.1 minutes at
   03:00 to 14.2 minutes at 15:00.
7. **Passenger counts.** One passenger was recorded on 2,399,396 trips.
   408,380 were missing and 39,387 fell outside integer counts 1–6.
   Use these coverage figures before estimating occupancy.
8. **Pickup geography.** Manhattan accounted for 89.0%
   of pickups. Airport pickup median duration was 34.5
   minutes and median positive fare was $54.10.
9. **Flows.** Manhattan to Manhattan was the largest borough pair with
   2,940,207 trips. Airport zones remain in their lookup boroughs
   for this comparison, with non-NYC boroughs folded into the unknown group.
10. **Fare sensitivity.** The positive-fare median was $13.89
    with all operational flags retained and $13.92
    among rows with no operational flags. The 95th percentile moved from
    $63.20 to $60.40.

The bootstrap uses 10,000 independent within-group resamples of April dates, with
22 weekdays and 8 weekend dates. Dates
are weighted equally. Intervals describe variability under an exchangeable-date assumption.
Serial dependence, holidays, weather and special events can weaken that assumption, and
one month limits generalization. These comparisons are observational associations.
Trip counts reflect completed reported yellow taxi activity and cannot measure unmet demand.
