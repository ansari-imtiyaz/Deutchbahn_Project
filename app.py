"""Frankfurt to Munich train reliability: interactive dashboard.

Run:  streamlit run app.py

How we proceed:
  1. Load the data and check it      (src/load_data.py)
  2. Add the columns we need         (src/prepare_data.py)
  3. Answer the business questions   (src/analyze.py)
  4. Show the answers, with filters  (this file)
"""
import streamlit as st

from src.analyze import WEEKDAYS, WINDOWS, delay_change, reliability, station_delay
from src.load_data import check_data, load_data
from src.prepare_data import prepare_data

st.set_page_config(page_title="Frankfurt to Munich reliability", layout="wide")


@st.cache_data  # read the files once, not after every click
def get_data():
    journeys, stops = load_data()          # Step 1: load
    check_data(journeys, stops)            #         and check
    return journeys, stops


journeys, stops = get_data()

# --- Filters in the sidebar ---
st.sidebar.header("Filters")
late_minutes = st.sidebar.slider("Count as late from (minutes)", 5, 60, 20, step=5)
df = prepare_data(journeys, late_minutes)  # Step 2: recalculated when the slider moves
years = sorted(df.planned_departure.dt.year.unique().tolist())
chosen_years = st.sidebar.multiselect("Year", years, default=years)
chosen_days = st.sidebar.multiselect("Weekday", WEEKDAYS, default=WEEKDAYS)
chosen_windows = st.sidebar.multiselect("Departure window", WINDOWS, default=WINDOWS)

view = df[df.planned_departure.dt.year.isin(chosen_years)
          & df.weekday.isin(chosen_days)
          & df.window.isin(chosen_windows)]

st.title("Frankfurt to Munich: train reliability")
st.caption("ICE and IC, July 2024 to September 2026. Data: Deutsche Bahn, CC BY 4.0.")

if view.empty:
    st.warning("No trains match these filters.")
    st.stop()

# --- Key figures ---
c1, c2, c3, c4 = st.columns(4)
c1.metric("Departures", f"{len(view):,}")
c2.metric("Cancelled", f"{view.cancelled.mean():.1%}")
c3.metric(f"{late_minutes}+ min late or cancelled", f"{view.late_or_cancelled.mean():.1%}")
p90 = view.arrival_delay_min.quantile(0.9)
c4.metric("9 in 10 completed trips: delay up to",
          "n/a" if p90 != p90 else f"{p90:.0f} min")  # p90 != p90 means "empty"

with st.expander("What do these four figures mean?"):
    st.markdown(f"""
- **Departures:** trains from Frankfurt to Munich that match your filters.
- **Cancelled:** share of departures where the Frankfurt departure or Munich arrival was cancelled.
- **{late_minutes}+ min late or cancelled:** share that reached Munich at least {late_minutes} minutes late, or was cancelled. Lower is better.
- **9 in 10 completed trips:** 90% of trains that ran were delayed by this much or less. Cancelled trains are not included.
""")

# --- Charts ---
left, right = st.columns(2)
left.subheader("Late or cancelled by departure hour (%)")
left.caption(f"Share of trains at each departure hour that arrived {late_minutes}+ minutes late "
             "or were cancelled. Lower bars are better. Hours with few trains can mislead.")
by_hour = reliability(view, "hour")
left.bar_chart(by_hour.late_pct, color="#7BA7D7")
left.info(f"**What it shows:** for each scheduled departure hour (0-23), the percentage of trains "
          f"that were {late_minutes}+ minutes late or cancelled. A taller bar means less reliable.")
common = by_hour[by_hour.departures >= 200]  # ignore hours with very few trains
if len(common) > 1:
    left.markdown(f"**In your selection:** best hour {common.late_pct.idxmin():02d}:00 "
                  f"({common.late_pct.min():.1f}%), worst {common.late_pct.idxmax():02d}:00 "
                  f"({common.late_pct.max():.1f}%). Hours with 200+ departures only.")
right.subheader("Late or cancelled by month (%)")
right.caption(f"How the share of trains {late_minutes}+ minutes late or cancelled changes over time. "
              "Peaks are months with more problems. The chart does not show their cause.")
by_month = reliability(view, "month")
right.line_chart(by_month.late_pct, color="#9C8AC9")
right.info(f"**What it shows:** how the percentage of trains {late_minutes}+ minutes late or cancelled "
           f"changed from month to month. A rising line means reliability got worse.")
if len(by_month) > 1:
    right.markdown(f"**In your selection:** best month {by_month.late_pct.idxmin():%B %Y} "
                   f"({by_month.late_pct.min():.1f}%), worst {by_month.late_pct.idxmax():%B %Y} "
                   f"({by_month.late_pct.max():.1f}%).")

st.subheader("Average delay by station, in minutes (routes differ)")
st.caption("Average delay recorded at each station: departure delay, or arrival delay in Munich. "
           "Longer bars mean more delay there. Trains take different routes, so compare with care.")
station = station_delay(stops[stops.journey_id.isin(view.journey_id)])
if station.empty:
    st.info("Too few records per station for these filters.")
else:
    st.bar_chart(station.avg_delay, horizontal=True, sort=False, color="#72B5A4")
    st.info("**What it shows:** the average delay in minutes recorded at each station. A longer bar "
            "means trains were later there. Trains take different routes, so do not read it as one "
            "line from Frankfurt to Munich. Cancelled stops are not included.")
    st.markdown(f"**In your selection:** highest average at {station.avg_delay.idxmax()} "
                f"({station.avg_delay.max():.1f} min).")

st.subheader("Where delay changes between stops (average minutes)")
st.caption("How delay changes from one stop to the next. A positive value means trains lost time "
           "on that section, a negative value means they made some up.")
selected_stops = stops[stops.journey_id.isin(view.journey_id)]
change = delay_change(selected_stops)
if change.empty:
    st.info("Too few records per section for these filters.")
else:
    st.bar_chart(change.avg_change, horizontal=True, sort=False, color="#D9A56C")
    st.info("**What it shows:** how much the delay changes between two neighbouring stops, on average. "
            "Above 0 means trains lost more time on that section. Below 0 means they caught up. "
            "It shows where delay grows, not why.")
    st.markdown(f"**In your selection:** biggest increase on {change.avg_change.idxmax()} "
                f"({change.avg_change.max():+.1f} min).")

st.subheader("Numbers by departure hour")
st.caption("departures: number of trains. late_pct: percentage late or cancelled. "
           "p90_delay: 9 in 10 completed trips were delayed by this many minutes or less.")
st.dataframe(reliability(view, "hour").round(1))
st.info("**How to read the table:** one row per departure hour. **departures** is the number of trains, "
        "**late_pct** the percentage late or cancelled, and **p90_delay** the delay in minutes that "
        "9 in 10 completed trips did not exceed. Hours with few departures can be misleading.")