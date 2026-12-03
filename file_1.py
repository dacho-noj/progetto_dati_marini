import requests
import sqlite3
import urllib
from config import SPOTS, MARINE_VARIABLES 
from datetime import datetime, timezone



# print("\nData's first 5 times: ", data["hourly"]["time"][:5])
# print("\nData's first 5 wave's heights: ", data["hourly"]["wave_height"][:5])
# print("\nData's first 5 wave's periods: ", data["hourly"]["wave_period"][:5])
# print("\nData's first 5 sea surface temperatures: ", data["hourly"]["sea_surface_temperature"][:5], "\n")


variabili = ["wave_height", "wave_period", "sea_surface_temperature"]

# for ora, altezza, periodo, temperatura in zip(h["time"], h["wave_height"], h["wave_period"], h["sea_surface_temperature"]):
#     print(f"Ora: {ora} | Onda: {altezza} | Periodo: {periodo} | Temperatura: {temperatura}")



# conn = sqlite3.connect("pesca.db")
# cursor = conn.cursor()


# for i in range(len(h["time"])):
#     for var in variabili:
#         cursor.execute("""
#             INSERT OR IGNORE INTO measures (ts_valid, ts_emission, spot_id, variable, depth_m, value, source, type)
#             VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
#             (h["time"][i], now_utc, 1, var, 0, h[var][i], "open-meteo", "forecast")
#             )

# conn.commit()

# cursor.execute("SELECT COUNT(*) FROM measures")
# print("Righe totali nel database:", cursor.fetchone()[0])

# conn.close()





url_marine = "https://marine-api.open-meteo.com/v1/marine"
now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
conn = sqlite3.connect("pesca.db")
cursor = conn.cursor()





for spot in SPOTS:
    parametri = {
        "latitude": spot["latitude"],
        "longitude": spot["longitude"],
        "hourly": ",".join(MARINE_VARIABLES),
        "forecast_days": 1
    }

    resp = requests.get(url_marine, params=parametri)
    data = resp.json()
    h = data["hourly"]
    print(f"Dati salvati per spot {spot["name"]}")
    for i in range(len(h["time"])):
        for var in MARINE_VARIABLES:
            cursor.execute("""
                INSERT OR IGNORE INTO measures (ts_valid, ts_emission, spot_id, variable, depth_m, value, source, type)
                VALUES(?, ?, ?, ?, ?, ?, ?, ?)""",
                (h["time"][i], now_utc, spot["id"], var, 0, h[var][i], "open-meteo", "forecast")
            )


conn.commit()
cursor.execute("SELECT spot_id, COUNT(*) FROM measures GROUP BY spot_id")
print(cursor.fetchall())

conn.close()

    # print(f"Spot: {spot["name"]}  |   Latitudine: {spot["latitude"]}  |  Longitudine: {spot["longitude"]}")







    # for var in MARINE_VARIABLES:
    #     print(f"\nZona: {spot["name"]}  |  Longitudine: {spot["longitude"]}  |  Latitude: {spot["latitude"]}  |  {var}") 














