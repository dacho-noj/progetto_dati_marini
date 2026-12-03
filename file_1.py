import requests
import sqlite3
from datetime import datetime, timezone

x = requests.get('https://marine-api.open-meteo.com/v1/marine?latitude=41.65&longitude=12.20&hourly=wave_height,wave_period,sea_surface_temperature&forecast_days=1')
data = x.json()
# print("\nData's first 5 times: ", data["hourly"]["time"][:5])
# print("\nData's first 5 wave's heights: ", data["hourly"]["wave_height"][:5])
# print("\nData's first 5 wave's periods: ", data["hourly"]["wave_period"][:5])
# print("\nData's first 5 sea surface temperatures: ", data["hourly"]["sea_surface_temperature"][:5], "\n")


h = data["hourly"]
variabili = ["wave_height", "wave_period", "sea_surface_temperature"]

# for ora, altezza, periodo, temperatura in zip(h["time"], h["wave_height"], h["wave_period"], h["sea_surface_temperature"]):
#     print(f"Ora: {ora} | Onda: {altezza} | Periodo: {periodo} | Temperatura: {temperatura}")


now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")

conn = sqlite3.connect("pesca.db")
cursor = conn.cursor()


for i in range(len(h["time"])):
    for var in variabili:
        cursor.execute("""
            INSERT OR IGNORE INTO measures (ts_valid, ts_emission, spot_id, variable, depth_m, value, source, type)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (h["time"][i], now_utc, 1, var, 0, h[var][i], "open-meteo", "forecast")
            )

conn.commit()

cursor.execute("SELECT COUNT(*) FROM measures")
print("Dati dell'API inseriti nel database: ", cursor.fetchone()[0])

conn.close()













