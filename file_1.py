# Main file where we execute the code to get our data for every measure in every spot

import requests
import sqlite3
import os
from config import SPOTS, MARINE_VARIABLES, WEATHER_VARIABLES   
from datetime import datetime, timezone, timedelta
from zoneinfo import ZoneInfo



current_directory = os.path.dirname(os.path.abspath(__file__))
path_db = os.path.join(current_directory, "pesca.db")
conn = sqlite3.connect(path_db)

# URLS for our APIs, one for marine data and one for weather data ( respetcively for MARINE_VARIABLES and WEATHER_VARIABLES )
url_marine = "https://marine-api.open-meteo.com/v1/marine"
url_weather = "https://api.open-meteo.com/v1/forecast"

# now_utc gets the current time
now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
cursor = conn.cursor()

# Cicle every spot, for heach of them get their latitude and longitude ( fundamental for APIs ), get their measured ( equals for every spot )
# forecast_days is for getting data for one day only
# daily is to get sunrise or sunset, which influences fishes activity
# Parameters are to be passed to the URL for our APIs
for spot in SPOTS:
    try:
        parameters_marine = {
            "latitude": spot["latitude"],
            "longitude": spot["longitude"],
            "hourly": ",".join(MARINE_VARIABLES),
            "forecast_days": 3
        }

        parameters_weather = {
            "latitude": spot["latitude"],
            "longitude": spot["longitude"],
            "hourly": ",".join(WEATHER_VARIABLES),
            "daily": "sunrise,sunset",
            "forecast_days": 3
        }
        
        # resp_marine will get data from marine's variables' API
        # Will be converted in JSON
        resp_marine = requests.get(url_marine, params=parameters_marine)
        resp_marine.raise_for_status()
        data_marine = resp_marine.json()
        h_marine = data_marine["hourly"]

        # resp_weather will get data from weather's variables' API
        # Will be converted in JSON
        resp_weather = requests.get(url_weather, params=parameters_weather)
        resp_weather.raise_for_status()
        data_weather = resp_weather.json()
        h_weather = data_weather["hourly"]

        # Cicle for every hour of the day
        for i in range(len(h_marine["time"])):
            # Cicle for every attribute in MARINE_VARIABLES ( 4 )
            for var in MARINE_VARIABLES:
                # Execute the query for every iteration ( around 96 times )
                cursor.execute("""
                    INSERT OR REPLACE INTO measures (ts_valid, ts_emission, spot_id, variable, depth_m, value, source, type)
                    VALUES(?, ?, ?, ?, ?, ?, ?, ?)""",
                    (h_marine["time"][i], now_utc, spot["id"], var, 0, h_marine[var][i], "open-meteo", "forecast")
                )

        # Cicle for every hour of the day
        for i in range(len(h_weather["time"])):
            # Cicle for every attribute in WEATHER_VARIABLES
            for var in WEATHER_VARIABLES:
                # Execute the query for every iteration
                cursor.execute("""
                    INSERT OR REPLACE INTO measures (ts_valid, ts_emission, spot_id, variable, depth_m, value, source, type)
                    VALUES(?, ?, ?, ?, ?, ?, ?, ?)""",
                    (h_weather["time"][i], now_utc, spot["id"], var, 0, h_weather[var][i], "open-meteo", "forecast")
                )

        d_weather = data_weather["daily"]
        for i in range(len(d_weather["time"])):
            for var in ["sunrise", "sunset"]:
                time_str = d_weather[var][i].split("T")[1]
                hours, minutes = time_str.split(":")
                minutes_value = int(hours) * 60 + int(minutes)

                cursor.execute("""
                INSERT OR REPLACE INTO measures (ts_valid, ts_emission, spot_id, variable, depth_m, value, source, type)
                    VALUES(?, ?, ?, ?, ?, ?, ?, ?)""",
                    (d_weather["time"][i], now_utc, spot["id"], var, 0, minutes_value, "open-meteo", "forecast")
                )
        download_at = datetime.now(ZoneInfo("Europe/Rome")).strftime("%Y-%m-%d %H:%M")
        print(f"Dati salvati per spot {spot['name']}  |  OPEN-METEO")
    # In case servers are down, Internet isn't optimal or any other exception, print the error and the spot it influences
    except Exception as e:
        print(f"Si è verificato un errore per lo spot {spot['name']}: {e}")

print(f"I dati sono stati scaricati alle {download_at} da OPEN-METEO")

# Automatically deletes data 30 days old
limit_30dd = (datetime.now(timezone.utc) - timedelta(days=30)).strftime("%Y-%m-%dT%H:%M:%S")
cursor.execute("DELETE FROM measures WHERE ts_valid < ?", (limit_30dd,))
conn.commit()
cursor.execute("SELECT spot_id, COUNT(*) FROM measures GROUP BY spot_id")
print(cursor.fetchall())

# cursor.execute("SELECT spot_id, COUNT(*) FROM measures WHERE value IS NULL GROUP BY spot_id")
# print("Valori vuoti per ogni spot: ", cursor.fetchall())
conn.close()

   













