import sqlite3 
import os

from datetime import datetime, timezone, timedelta
from config import SPOTS
from zoneinfo import ZoneInfo

current_directory = os.path.dirname(os.path.abspath(__file__))
path_db = os.path.join(current_directory, "pesca.db")


# -------------------------------------------------------------------------


# This function takes as arguments the ID for the spot your trying to get data of and the specific time for specific conditions
# Stores the result in current_data
# current_data is also used for: 
#                                   argument when storing data in 'advice' stored by evaluate_fishing function
#                                   getting wind_direction_10m, used for 'wind_dir' in classify_wind_direction
def get_spot_condition(spot_id: int, ts_valid: str, source: str = "open-meteo") -> dict:
    with sqlite3.connect(path_db) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT variable, value
            FROM measures
            WHERE spot_id = ?
            AND ts_valid = ?
            AND source = ?
        """, (spot_id, ts_valid, source))
        return dict(cursor.fetchall())


# -------------------------------------------------------------------------


# This function give a suggestion for the fishing style based on wind conditions
# Takes 'conditions' as argument ( this function stores the result in advice )
# When 'advice' is declared his value is stored by this function which originally takes current_data as argument ( search for 'advice' near the end of the file )
# When launching this function, current_data gets his name overwritte in conditions
# wave_height, wind_speed_10m, wind_gusts_10m are taken by current_data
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


# -------------------------------------------------------------------------


# This functions gives the coastline_orientation for a specific spot, takes spot_id as argument
# coastline_orientation is found directly in the spots table
# coastline_orientation will also be used for:
#                                                   classify_wind_direction, will be took as an argument
def get_coastline_orientation(spot_id: int) -> int:
    with sqlite3.connect(path_db) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT coastline_orientation 
            FROM spots
            WHERE id = ?
        """, (spot_id,))
        return cursor.fetchone()[0]


# -------------------------------------------------------------------------


# This function returns the general direction of the wind ( wind blows on your face, on your back or from your side )
# Takes as arguments coast_orientation and wind_dir
# wind_dir is took from current_data which takes all data from measures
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


# -------------------------------------------------------------------------


def get_light_score(now_minutes: int, sun_data: dict) -> int:
        sunrise = sun_data.get("sunrise", 0)
        sunset = sun_data.get("sunset", 0)

        dist_sunrise = abs(now_minutes - sunrise)
        dist_sunset = abs(now_minutes - sunset)

        if dist_sunrise <= 60 or dist_sunset <= 60:
            return 35
        elif dist_sunrise <= 120 or dist_sunset <= 120:
            return 20
        else:
            return 0


# -------------------------------------------------------------------------


def get_sea_score(current_data: dict, past_data: dict) -> int:
        current_wave_height = current_data.get("wave_height", 0)
        past_wave_height = past_data.get("wave_height", 0)

        wave_diff = current_wave_height - past_wave_height

        if wave_diff <= -0.15 and current_wave_height >= 0.4:
            return 40
        elif current_wave_height >= 0.5:
            return 25
        else:
            return 5 


# -------------------------------------------------------------------------



def get_period_score(current_data: dict) -> int:
        wave_period = current_data.get("wave_period", 0)
        
        if wave_period >= 7.0:
            return 25
        elif wave_period >= 5.5:
            return 15
        else:
            return 0


# -------------------------------------------------------------------------


def get_pressure_score(current_data: dict, past_data: dict) -> int:
        current_pressure = current_data.get('pressure_msl', 1015)
        past_pressure = past_data.get('pressure_msl', 1015)

        pressure_diff = current_pressure - past_pressure

        if pressure_diff <= -1.5:
            return 10
        elif pressure_diff < 0:
            return 5
        else: 
            return 0


# -------------------------------------------------------------------------


# This function is bullshit
def calculate_activity_index(now_minutes: int, sun_data: dict, current_data: dict, past_data: dict) -> int:
    light_score = get_light_score(now_minutes, sun_data) 
    sea_score = get_sea_score(current_data, past_data)
    period_score = get_period_score(current_data)
    pressure_score = get_pressure_score(current_data, past_data)
    
    return min(light_score + sea_score + period_score + pressure_score, 100)


# -------------------------------------------------------------------------


def analyze_sea_trend(current_data: dict, past_data: dict) -> str:
    current_wave = current_data.get("wave_height", 0)
    past_wave = past_data.get("wave_height", 0)
    diff = round(current_wave - past_wave, 2)

    if diff <= -0.15 and current_wave >= 0.4:
        return f"Mare in scaduta  -  {diff}m"

    elif diff >= 0.15:
        return f"Mare montante  -  {diff}m"
    
    else:
        return "Mare stabile"


# -------------------------------------------------------------------------


def analyze_tide_trend(current_real_data: dict, past_real_data: dict) -> str:
    current_real_wave = current_real_data.get("water_level")
    past_real_wave = past_real_data.get("water_level")


    if current_real_wave is None or past_real_wave is None:
        return "Dati marea non presenti!"
    else:
        real_diff = round(current_real_wave - past_real_wave, 2)
        if real_diff >= 0.05:
            return f"Marea crescente: {real_diff}m"
        elif real_diff <= -0.05:
            return f"Marea calente: {real_diff}m"
        else:
            return "Marea stazionaria"


# -------------------------------------------------------------------------


# This function gets the last downloaded conditions, takes as argument spot_id and ts_valid
def get_last_download_time(spot_id: int, ts_valid: str, source: str = "open-meteo") -> str:
    with sqlite3.connect(path_db) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT ts_emission
            FROM measures
            WHERE spot_id = ?
            AND ts_valid = ?
            AND SOURCE = ?
            LIMIT 1
        """, (spot_id, ts_valid, source))
        row = cursor.fetchone()
        return row[0] if row else "Sconosciuto"



# -------------------------------------------------------------------------


def get_latest_ispra_download(spot_id: int) -> tuple[str, dict]:
    with sqlite3.connect(path_db) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT MAX(ts_valid)
            FROM measures
            WHERE spot_id = ?
            AND source = 'ispra'
        """, (spot_id,))
        row = cursor.fetchone()
        if not row or not row[0]:
            return "", {}
        latest_ts = row[0]
        return latest_ts, get_spot_condition(spot_id, latest_ts, source="ispra")


# -------------------------------------------------------------------------


def get_telegram_report() -> str:
    now_dt = datetime.now(timezone.utc)
    now_utc = now_dt.strftime("%Y-%m-%dT%H:00")
    today_utc = now_dt.strftime("%Y-%m-%d")
    past_3h_utc = (now_dt - timedelta(hours=3)).strftime("%Y-%m-%dT%H:00")
    now_minutes = now_dt.hour * 60 + now_dt.minute
    italian_time = now_dt.astimezone(ZoneInfo("Europe/Rome")).strftime("%H:00")

    lines = [f"🌊 *BOLLETTINO PESCA - Ore {italian_time}*\n"]

    for spot in SPOTS:
        spot_id = spot["id"]
        current_data = get_spot_condition(spot_id, now_utc)
        past_data = get_spot_condition(spot_id, past_3h_utc)
        sun_data = get_spot_condition(spot_id, today_utc)

        latest_ispra_ts, current_real_data = get_latest_ispra_download(spot_id)
        if latest_ispra_ts:
            past_ispra_ts = (datetime.fromisoformat(latest_ispra_ts) - timedelta(hours=3)).strftime("%Y-%m-%dT%H:00")
            past_real_data = get_spot_condition(spot_id, past_ispra_ts, source="ispra")
        else:
            past_real_data = {}

        advice = evaluate_fishing(current_data)
        wind_type = classify_wind_direction(current_data.get("wind_direction_10m", 0), spot["coastline_orientation"])
        sea_trend = analyze_sea_trend(current_data, past_data)
        score = calculate_activity_index(now_minutes, sun_data, current_data, past_data)
        tide_trend = analyze_tide_trend(current_real_data, past_real_data)

        lines.append(
            f"📍 *{spot['name']}*\n"
            f"🎣 {advice} | Vento: {wind_type}\n"
            f"📊 Attività: *{score}/100* | {sea_trend}\n"
            f"🌊 Onda: {current_data.get('wave_height', 'N/D')}m | ISPRA: {current_real_data.get('water_level', 'N/D')}m ({tide_trend})\n"
        )

    return "\n".join(lines)


# -------------------------------------------------------------------------

# Variables for actual time in full or minutes, past hours ( to caldculate if fishs are going to be more active or not ) and italian time
now_dt = datetime.now(timezone.utc)
now_utc = now_dt.strftime("%Y-%m-%dT%H:00")
today_utc = now_dt.strftime("%Y-%m-%d")
past_3h_utc = (now_dt - timedelta(hours=3)).strftime("%Y-%m-%dT%H:00")
now_minutes = now_dt.hour * 60 + now_dt.minute
italian_time = now_dt.astimezone(ZoneInfo("Europe/Rome")).strftime("%H:00")


lines = []
# For cicle, for every spot in SPOTS ( 6 ) takes the id, the name, the coast_orientation and the last time the data is downloaded
# Converts the time for the download in italian time
for spot in SPOTS:
    spot_id = spot["id"]
    spot_name = spot["name"]
    coast_orientation = spot["coastline_orientation"]
    downloaded_at = get_last_download_time(spot_id, now_utc)
    italian_dl = (
        datetime.fromisoformat(downloaded_at)
        .replace(tzinfo=timezone.utc)
        .astimezone(ZoneInfo("Europe/Rome"))
        .strftime("%Y-%m-%d %H:%M")
    )

    latest_ispra_ts, current_real_data = get_latest_ispra_download(spot_id)
    if latest_ispra_ts:
        ispra_dl = get_last_download_time(spot_id, latest_ispra_ts, source="ispra")
        italian_ispra_dl = (
            datetime.fromisoformat(ispra_dl)
            .replace(tzinfo=timezone.utc)
            .astimezone(ZoneInfo("Europe/Rome"))
            .strftime("%Y-%m-%d %H:%M")
        )
        past_ispra_ts = (datetime.fromisoformat(latest_ispra_ts) - timedelta(hours=3)).strftime("%Y-%m-%dT%H:00")
        past_real_data = get_spot_condition(spot_id, past_ispra_ts, source="ispra")
    else:
        italian_ispra_dl = "N/D"
        past_real_data = {}

    current_data = get_spot_condition(spot_id, now_utc)
    past_data = get_spot_condition(spot_id, past_3h_utc)
    sun_data = get_spot_condition(spot_id, today_utc)

    wind_dir = current_data.get("wind_direction_10m", 0)

    advice = evaluate_fishing(current_data)
    wind_type = classify_wind_direction(wind_dir, coast_orientation)
    sea_trend = analyze_sea_trend(current_data, past_data)
    score = calculate_activity_index(now_minutes, sun_data, current_data, past_data)
    tide_trend = analyze_tide_trend(current_real_data, past_real_data)

    print(f"\n {spot_name}  |  Bollettino delle: {italian_time}  |  Dati scaricati alle: {italian_dl}\n Consiglio di pesca: {advice}  |  Vento: {wind_type}  |  Attività pesci: {score}/100  |  Stato della marea: {sea_trend}  |  Stato della marea ISPRA: {tide_trend}\n")
    for var1, val1 in current_data.items():
        print(f"   Dati attuali:   {var1}: {val1}")
    print("\n---------------------------------------------------------\n")
    for var2, val2 in past_data.items():
        print(f"   Dati passati:   {var2}: {val2}")
    print("\n---------------------------------------------------------\n")
    print(f"   Previsione delle: {italian_time}  |  Dati di ISPRA caricati alle {italian_ispra_dl}")
    for var3, val3 in current_real_data.items():
        print(f"   Dati reali attuali ISPRA:   {var3}: {val3}")
    print("\n---------------------------------------------------------\n")
    for var4, val4 in past_real_data.items():
        print(f"   Dati reali passati ISPRA:   {var4}: {val4}")




# print(f"Funzione condizioni per spot:  {get_spot_condition(1, now_utc)}")

# print(f"Pressione attuale: {current_pressure}")
# print(f"Pressione passata ( 3 ore fa ): {past_pressure}")

# print("Indice attività:", punteggio)







