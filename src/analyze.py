"""Step 3: answer the business questions."""

WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
WINDOWS = ["Night (00-05)", "Early morning (05-09)", "Midday (09-14)",
           "Afternoon (14-19)", "Evening (19-24)"]


def reliability(df, by):
    """Departures, share of problem trips and 90th percentile delay per group."""
    table = df.groupby(by).agg(
        departures=("journey_id", "size"),
        late_pct=("late_or_cancelled", "mean"),
        # 9 in 10 completed trips had at most this delay (cancelled trips have none)
        p90_delay=("arrival_delay_min", lambda s: s.quantile(0.9)),
    )
    table["late_pct"] *= 100
    return table


def station_delay(stops):
    """Average delay at each station with enough records."""
    table = stops.groupby("station").agg(
        records=("delay_min", "count"),
        avg_delay=("delay_min", "mean"),
        position=("stop_order", "mean"),  # used to sort roughly along the journey
    )
    return table[table.records >= 1000].sort_values("position")


def delay_change(stops):
    """Where does delay grow? Compare each stop with the one before it."""
    s = stops.sort_values(["journey_id", "stop_order"]).copy()
    previous = s.groupby("journey_id")[["station", "stop_order", "delay_min"]].shift()
    s["section"] = previous.station + " > " + s.station
    s["change_min"] = s.delay_min - previous.delay_min
    # Only compare direct neighbours; skip gaps where a stop was not recorded
    s = s[(s.stop_order - previous.stop_order == 1) & s.change_min.notna()]
    table = s.groupby("section").agg(trips=("change_min", "size"),
                                     avg_change=("change_min", "mean"))
    return table[table.trips >= 1000].sort_values("avg_change", ascending=False)
