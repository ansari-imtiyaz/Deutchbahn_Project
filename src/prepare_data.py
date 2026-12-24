"""Step 2: add the columns we need for the analysis."""

# A trip counts as a problem if it arrives this many minutes late, or is cancelled
LATE_MINUTES = 20


def prepare_data(journeys, late_minutes=LATE_MINUTES):
    df = journeys.copy()  # never change the original table
    df["hour"] = df.planned_departure.dt.hour
    df["weekday"] = df.planned_departure.dt.day_name().str[:3]
    df["month"] = df.planned_departure.dt.to_period("M").dt.to_timestamp()
    # Cancelled trains are included. Leaving them out would make the service look better.
    df["late_or_cancelled"] = (df.cancelled == 1) | (df.arrival_delay_min >= late_minutes)
    # Time windows are easier for a travel policy than single hours
    df["window"] = df.hour.map(time_window)
    return df


def time_window(hour):
    if hour < 5:
        return "Night (00-05)"
    if hour < 9:
        return "Early morning (05-09)"
    if hour < 14:
        return "Midday (09-14)"
    if hour < 19:
        return "Afternoon (14-19)"
    return "Evening (19-24)"
