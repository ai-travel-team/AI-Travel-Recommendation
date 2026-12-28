
import pandas as pd
import requests
import time
from pathlib import Path

destinations = pd.read_csv("data/raw/destinations.csv")

output_file = Path("data/raw/weather.csv")

start_date = "2015-01-01"
end_date = "2025-12-31"

# Load previously collected data
if output_file.exists():
    existing_df = pd.read_csv(output_file)
else:
    existing_df = pd.DataFrame()

for _, place in destinations.iterrows():

    name = place["destination"]
    latitude = place["latitude"]
    longitude = place["longitude"]

    # Skip destinations already collected
    if not existing_df.empty and "destination" in existing_df.columns:
        previous = existing_df[existing_df["destination"] == name]

        if len(previous) >= 4000:
            print(f"\nSkipping {name}: data already collected.")
            continue

    print(f"\nCollecting data for {name}...")
    print(f"Coordinates: {latitude}, {longitude}")

    url = "https://archive-api.open-meteo.com/v1/archive"

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "start_date": start_date,
        "end_date": end_date,
        "daily": [
            "temperature_2m_mean",
            "temperature_2m_max",
            "temperature_2m_min",
            "precipitation_sum",
            "relative_humidity_2m_mean",
            "wind_speed_10m_max"
        ],
        "timezone": "Asia/Kolkata"
    }

    for attempt in range(5):
        try:
            response = requests.get(url, params=params, timeout=90)
            response.raise_for_status()

            data = response.json()

            weather = pd.DataFrame(data["daily"])
            weather.insert(0, "destination", name)

            # Replace any incomplete previous data for this destination
            if not existing_df.empty:
                existing_df = existing_df[
                    existing_df["destination"] != name
                ]

            existing_df = pd.concat(
                [existing_df, weather],
                ignore_index=True
            )

            existing_df.to_csv(output_file, index=False)

            print(f"Collected {len(weather)} daily records.")
            print(f"Total records saved: {len(existing_df)}")

            break

        except requests.exceptions.HTTPError as e:

            if response.status_code == 429:
                wait_time = 30 * (2 ** attempt)
                print(
                    f"Rate limited. Waiting {wait_time} seconds..."
                )
                time.sleep(wait_time)
            else:
                print(f"HTTP error for {name}: {e}")
                break

        except Exception as e:
            print(f"Error collecting {name}: {e}")
            break

    time.sleep(10)

print("\nWeather collection process finished.")
print("Total records:", len(existing_df))
print("Saved to:", output_file)
