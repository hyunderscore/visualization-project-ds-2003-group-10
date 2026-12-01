from pathlib import Path
import pandas as pd


data_dir = Path(__file__).resolve().parent / "data"
files = sorted(data_dir.glob("JC-??????-citibike-tripdata.csv"))


trips = pd.concat(
    [
        pd.read_csv(
            file,
            dtype={
                "ride_id": "string",
                "start_station_id": "string",
                "end_station_id": "string"
            },
            parse_dates=["started_at", "ended_at"]
        )
        for file in files
    ],
    ignore_index=True
)


trips = trips.drop_duplicates()


print("Number of files:", len(files))
print("Total trips:", len(trips))
print(trips.columns.tolist())


trips["month"] = trips["started_at"].dt.month
trips["hour"] = trips["started_at"].dt.hour


trips["day_type"] = trips["started_at"].dt.dayofweek.map(
    lambda d: "Weekend" if d >= 5 else "Weekday"
)


season_map = {
    12: "Winter", 1: "Winter", 2: "Winter",
    3: "Spring", 4: "Spring", 5: "Spring",
    6: "Summer", 7: "Summer", 8: "Summer",
    9: "Fall", 10: "Fall", 11: "Fall"
}

trips["season"] = trips["month"].map(season_map)

print(trips[["month", "hour", "day_type", "season"]].head())

station_frames = []

for direction, prefix, time_col in [
    ("Departures", "start", "started_at"),
    ("Arrivals", "end", "ended_at")
]:
    stations = pd.DataFrame({
        "station_id": trips[f"{prefix}_station_id"],
        "station": trips[f"{prefix}_station_name"],
        "lat": trips[f"{prefix}_lat"],
        "lng": trips[f"{prefix}_lng"],
        "rider": trips["member_casual"],
        "bike": trips["rideable_type"],
        "direction": direction,
        "hour": trips[time_col].dt.hour,
        "season": trips[time_col].dt.month.map(season_map),
        "day_type": trips[time_col].dt.dayofweek.map(
            lambda d: "Weekend" if d >= 5 else "Weekday"
        )
    })

    station_frames.append(stations)

station_data = pd.concat(station_frames, ignore_index=True)

station_data = station_data.dropna(
    subset=["station_id", "station", "lat", "lng",
            "hour", "season"]
)

print(station_data.head())
print("Station records:", len(station_data))
print("Unique stations:", station_data["station_id"].nunique())

print(station_data.groupby("direction")["station_id"].nunique())

print(station_data[["lat", "lng"]].describe())

print(station_data["station"].value_counts().head(10))

local_ids = station_data.loc[
    station_data["direction"] == "Departures",
    "station_id"
].unique()

station_data = station_data[
    station_data["station_id"].isin(local_ids)
].copy()

station_info = station_data.groupby("station_id").agg(
    station=("station", "first"),
    lat=("lat", "median"),
    lng=("lng", "median")
).reset_index()

place_data = station_data.groupby([
    "station_id",
    "rider",
    "bike",
    "direction",
    "hour",
    "season",
    "day_type"
]).size().reset_index(name="trips")

place_data = place_data.merge(
    station_info, on="station_id"
)

place_data.to_csv(
    data_dir / "q2_place.csv", index=False
)

print("Unique stations:", place_data["station_id"].nunique())
print("Aggregated rows:", len(place_data))
print("Saved q2_place.csv")

local_ids = station_data.loc[
    station_data["direction"] == "Departures",
    "station_id"
].unique()

station_data = station_data[
    station_data["station_id"].isin(local_ids)
].copy()

station_info = station_data.groupby("station_id").agg(
    station=("station", "first"),
    lat=("lat", "median"),
    lng=("lng", "median")
).reset_index()

place_data = station_data.groupby([
    "station_id",
    "rider",
    "bike",
    "direction",
    "hour",
    "season",
    "day_type"
]).size().reset_index(name="trips")

place_data = place_data.merge(
    station_info, on="station_id"
)

place_data.to_csv(
    data_dir / "q2_place.csv", index=False
)

print("Unique stations:", place_data["station_id"].nunique())
print("Aggregated rows:", len(place_data))
print("Saved q2_place.csv")