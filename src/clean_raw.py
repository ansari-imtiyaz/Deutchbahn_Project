import sys
import pandas as pd

raw = pd.read_parquet(sys.argv[1])  # one monthly file, e.g. data-2024-07.parquet

# 1. Keep long-distance trains and remove duplicate rows
df = raw[raw.train_type.isin(["ICE", "IC"])].drop_duplicates(subset="id").copy()

# 2. One ID per train run: the stop ID without its last part (the stop number)
df["journey_id"] = df.id.str.rsplit("-", n=1).str[0]

# 3. Keep runs that call at Frankfurt first and Munich later
start = df[df.station_name == "Frankfurt (Main) Hbf"].groupby("journey_id").train_line_station_num.min()
end = df[df.station_name == "München Hbf"].groupby("journey_id").train_line_station_num.max()
both = pd.concat([start.rename("start"), end.rename("end")], axis=1).dropna()
both = both[both.start < both.end]

# 4. Keep only the stops from Frankfurt to Munich
df = df.join(both, on="journey_id", how="inner")
df = df[df.train_line_station_num.between(df.start, df.end)]
df = df.sort_values(["journey_id", "train_line_station_num"]).drop(columns=["start", "end"])

df.to_csv("clean_stops.csv", index=False)
print("Raw rows:", len(raw), " Clean rows:", len(df), " Journeys:", df.journey_id.nunique())