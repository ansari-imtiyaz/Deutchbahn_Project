# Frankfurt to Munich: which train should a business traveller book?

## Main finding
Book a **05:00 to 09:00 departure** when you can.

| Departure window | Departures | 20+ min late or cancelled | 9 in 10 completed trips: delay up to |
|---|---|---|---|
| Night (00-05) | 2,035 | 22.4% | 34 min |
| **Early morning (05-09)** | 4,165 | **25.9%** | **34 min** |
| Midday (09-14) | 6,547 | 40.0% | 48 min |
| Afternoon (14-19) | 6,609 | 43.1% | 58 min |
| Evening (19-24) | 2,475 | 44.1% | 61 min |

Suggested travel rule: allow about **35 minutes** of buffer for an early morning train and
**60 minutes** for an afternoon or evening train. Have a backup plan: a buffer does not help
if the train is cancelled. Night departures score well but are impractical for most meetings.

## Findings
1. Early morning departures (05:00-09:00) were late or cancelled 25.9% of the time,
   compared with 43.1% in the afternoon.
2. Among weekdays, Thursday was worst (about 43%) and Sunday best (about 30%).
3. Delay increased most on the first section out of Frankfurt.

## Recommended decisions
| Decision | Why |
|---|---|
| Book 05:00-09:00 departures for important meetings | Fewer late or cancelled trains than later in the day |
| Allow about 35 min buffer in the morning, 60 min in the afternoon or evening | Roughly covers 9 in 10 completed trips |
| Have a backup plan, such as an earlier train or an online option | A buffer does not help if the train is cancelled |

## What I would check next
- Why some trains are recorded as arriving very early
- Whether the pattern is the same in each year

## How to run

### 1. Install Python
Install Python 3.10 or newer from https://www.python.org/downloads/.
On Windows, if the installer offers "Add python.exe to PATH", tick it.

### 2. Open the project folder
Unzip `db_project.zip`. Open a terminal (Windows: PowerShell, Mac: Terminal) and go into the folder:

    cd path/to/db_project

You should be in the folder that contains `app.py`.

### 3. Create a virtual environment (once)
This keeps the project's packages separate from the rest of your computer.

    python -m venv .venv

On Mac or Linux, use `python3` if `python` is not found.

### 4. Activate it (every time you open a new terminal)

    # Windows PowerShell
    .venv\Scripts\Activate.ps1

    # Mac or Linux
    source .venv/bin/activate

### 5. Install the packages (once)

    python -m pip install -r requirements.txt

### 6. Start the dashboard

    python -m streamlit run app.py

Your browser should open at http://localhost:8501. If it does not, copy that address into the browser.
To stop the app, press `Ctrl + C` in the terminal.

### If something goes wrong
| Problem | What to do |
|---|---|
| `python` is not recognised | Windows: try `py` instead. Mac or Linux: try `python3` |
| PowerShell blocks the activate script | Run `Set-ExecutionPolicy -Scope Process RemoteSigned`, then activate again |
| `No module named streamlit` | Activate the environment (step 4), then repeat step 5 |
| `File does not exist: app.py` | You are in the wrong folder. Repeat step 2 |
| `FileNotFoundError` for a CSV | Check that `data/` contains `journeys.csv` and `stops.csv` |

## How the project works
| Step | File | What it does |
|---|---|---|
| 1. Load and check | `src/load_data.py` | Reads the CSV files and tests IDs and missing values |
| 2. Prepare | `src/prepare_data.py` | Adds hour, weekday, month, time window and late-or-cancelled |
| 3. Analyse | `src/analyze.py` | Reliability by time, delay by station, delay change between stops |
| 4. Dashboard | `app.py` | Interactive Streamlit dashboard |

The dashboard has filters for year, weekday and departure window, and a slider for what counts as late.
The figures in this README use the default of 20 minutes.

## Data
| File | One row is | Rows |
|---|---|---|
| `data/journeys.csv` | one departure | 21,831 |
| `data/stops.csv` | one recorded stop of a departure | 133,794 |

The tables join on `journey_id`. Times are German local time.

## Raw data and cleaning
The raw data comes from the Hugging Face dataset `piebro/deutsche-bahn-data`, which holds
monthly Parquet files built from Deutsche Bahn's public APIs. In the monthly processed
files, one row is one train at one stop.

### Cleaning already done by the StormyTrains project
| Step | Why |
|---|---|
| Kept Frankfurt to Munich journeys | Matches the business question |
| Kept one journey per departure (1,424 removed) | Some departures appeared under two train numbers |
| Removed 193 unusual journeys | Planned at over 7 hours, or Frankfurt or Munich added as an extra stop |
| Kept only stations present in every month | Keeps the station set comparable over time |

### Preparation for this project
| Step | Why |
|---|---|
| Merged two journey files into one | They were split for machine learning, which this project does not use |
| Selected and renamed columns | Easier to read |
| Left times and delays empty for cancelled events | A cancelled train has no real delay |
| Checked IDs and missing values | To avoid wrong counts |

### Optional: clean a raw file yourself
Download one monthly file from the `monthly_processed_data` folder of the Hugging Face dataset, then run:

    python src/clean_raw.py path/to/data-2024-07.parquet

It writes `clean_stops.csv`. This simplified script does not repeat every rule above, so its results
will not match `data/stops.csv` exactly, and the dashboard does not use its output.

## Where delay grows
The largest average increases are on the first section out of Frankfurt:
to Aschaffenburg (+4.9 min) and to Mannheim (+3.8 min). See the chart in the dashboard.
This shows where delay increases, not what causes it.

## Decisions
- **Cancelled trains count as a problem.** Leaving them out would flatter the service.
- **"Late" means 20 minutes or more**, a threshold chosen for business meetings.
  Move the slider to test another.
- **Very early arrivals are kept** (26 over 15 minutes early), since they cannot be verified.

## Limits
- One route, ICE and IC only. This is not Deutsche Bahn's overall performance.
- Past data shows patterns, not a guarantee for a particular train.
- Where no change was reported, the actual time equals the planned time.
- A departure listed under two train numbers is counted once, preferring the one that ran.
- Journeys planned at over 7 hours, or with Frankfurt or Munich added as an extra stop, are excluded.

## Source and licence
Deutsche Bahn data, CC BY 4.0, collected in
[piebro/deutsche-bahn-data](https://huggingface.co/datasets/piebro/deutsche-bahn-data).
Route dataset from [BlueJ1/StormyTrains](https://github.com/BlueJ1/StormyTrains)
(MIT licence, see `LICENSE_StormyTrains.txt`). Changes: converted to CSV, columns selected and
renamed, two sets merged, times and delays left empty for cancelled events.