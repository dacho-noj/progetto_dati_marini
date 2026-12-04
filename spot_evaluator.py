import sqlite3
import os
from datetime import datetime, timezone, timedelta

current_directory = os.path.dirname(os.path.abspath(__file__))
path_db = os.path.join(current_directory, "pesca.db")

now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:00")


def get_spot_condition(spot_id: int, ts_valid: str) -> dict:
    with sqlite3.connect(path_db) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT variable, value
            FROM measures
            WHERE spot_id = ?
            AND ts_valid = ?
        """, (spot_id, ts_valid))
        return dict(cursor.fetchall())

# print(f"Funzione condizioni per spot:  {get_spot_condition(1, now_utc)}")

now_dt = datetime.now(timezone.utc)

today_utc = now_dt.strftime("%Y-%m-%d")
past_3h_utc = (now_dt - timedelta(hours=3)).strftime("%Y-%m-%dT%H:00")

current_data = get_spot_condition(1, now_utc)
past_data = get_spot_condition(1, past_3h_utc)
sun_data = get_spot_condition(1, today_utc)

now_minutes = now_dt.hour * 60 + now_dt.minute

current_pressure = current_data.get('pressure_msl')
past_pressure = past_data.get('pressure_msl')

print(current_pressure)
print(past_pressure)

def evaluate_fishing(conditions: dict) -> str:
    
    wave_m = conditions.get('wave_height', 0)
    wind_s = conditions.get('wind_speed_10m', 0)
    wind_g = conditions.get('wind_gusts_10m', 0) 


    if(wave_m >= 1.8 or wind_s >= 35 or wind_g >= 45):
        return "Pericolo!"
    elif wave_m >= 0.5:
        return "Surfcasting"
    else: 
        return "Spinning/Bolognese"

advice = evaluate_fishing(current_data)

def get_coastline_orientation(spot_id: int) -> int:
    with sqlite3.connect(path_db) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT coastline_orientation 
            FROM spots
            WHERE id = ?
        """, (spot_id,))
        return cursor.fetchone()[0]

coast_orientation = get_coastline_orientation(1)
wind_dir = get_spot_condition(1, now_utc).get("wind_direction_10m", 0)

def classify_wind_direction(wind_dir: float, coast_orientation: int) -> str:
    diff = abs(wind_dir - coast_orientation) % 360
    if diff > 180:
        diff = 360 - diff

    if diff <= 60:
        return "Onshore"
    elif diff >= 120:
        return "Offshore"
    else:
        return "Lateral"

wind_type = classify_wind_direction(wind_dir, coast_orientation)

sunrise = sun_data.get("sunrise", 0)
sunset = sun_data.get("sunset", 0)

def calculate_activity_index(now_minutes: int, sun_data: dict, current_pressure: float, past_pressure: float) -> int:

    dist_sunrise = abs(now_minutes - sunrise)
    dist_sunset = abs(now_minutes - sunset)
    light_score = 0


    if dist_sunrise <= 60 or dist_sunset <= 60:
        light_score = 40
    elif dist_sunrise <= 120 or dist_sunset <= 120:
        light_score = 20

    pressure_diff = current_pressure - past_pressure
    pressure_score = 0
    if pressure_diff <= -1.5:
        pressure_score = 30
    elif pressure_diff < 0:
        pressure_score = 15

    return min(30 + light_score + pressure_score, 100)

punteggio = calculate_activity_index(now_minutes, sun_data, current_pressure, past_pressure)
print("Indice attività:", punteggio)










