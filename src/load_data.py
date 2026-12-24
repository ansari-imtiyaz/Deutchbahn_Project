"""Step 1: load the two CSV files and check that we can trust them."""
from pathlib import Path

import pandas as pd

# Build paths from this file's location, so the script works from any folder
DATA = Path(__file__).resolve().parent.parent / "data"


def load_data():
    # parse_dates turns text into real date-times, so we can read hour and weekday
    journeys = pd.read_csv(DATA / "journeys.csv", parse_dates=[
        "planned_departure", "actual_departure", "planned_arrival", "actual_arrival"])
    stops = pd.read_csv(DATA / "stops.csv",
                        parse_dates=["planned_time", "reported_time"])
    return journeys, stops


def check_data(journeys, stops):
    # Each departure must appear once, otherwise all our counts would be wrong
    assert journeys.journey_id.is_unique, "duplicate journeys"
    # Every stop must belong to a known journey
    assert stops.journey_id.isin(journeys.journey_id).all(), "stop without journey"
    # Only cancelled trains are allowed to have no arrival delay
    ran = journeys[journeys.cancelled == 0]
    assert ran.arrival_delay_min.notna().all(), "completed train without delay"
