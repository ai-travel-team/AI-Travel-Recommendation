
import requests
import pandas as pd
import time

INPUT_FILE = "data/raw/destinations.csv"
OUTPUT_FILE = "data/raw/destination_coordinates.csv"

destinations = pd.read_csv(INPUT_FILE)

results = []

for _, row in destinations.iterrows():

    query = f"{row['destination']}, {row['district']}, Maharashtra"

    url = "https://geocoding-api.open-meteo.com/v1/search"

    params = {
        "name": query,
        "count": 5,
        "language": "en",
        "format": "json",
        "countryCode": "IN"
    }

    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()

    data = response.json()
    matches = data.get("results", [])

    if matches:
        place = matches[0]

        results.append({
            "destination": row["destination"],
            "latitude": place["latitude"],
            "longitude": place["longitude"],
            "matched_name": place["name"],
            "matched_admin": place.get("admin1", ""),
            "matched_country": place.get("country", "")
        })

        print(f"Found: {row['destination']}")

    else:
        print(f"Not found: {row['destination']}")

    time.sleep(0.2)

coordinates = pd.DataFrame(results)
coordinates.to_csv(OUTPUT_FILE, index=False)

print("\nCoordinates saved:", OUTPUT_FILE)
print(coordinates)
