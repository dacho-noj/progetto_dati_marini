from datetime import datetime, timezone
from zoneinfo import ZoneInfo
import requests
import sqlite3
import os
from config import SPOTS
from bs4 import BeautifulSoup

current_directory = os.path.dirname(os.path.abspath(__file__))
path_db = os.path.join(current_directory, "pesca.db")

ISPRA_VAR_MAP = {
    "LIVELLO IDROMETRICO": "water_level",
    "TEMPERATURA ACQUA": "sea_surface_temperature",
    "PRESSIONE ATMOSFERICA": "pressure_msl",
    "DIREZIONE VENTO": "wind_direction_10m",
    "VELOCITÀ VENTO": "wind_speed_10m"
}


def fetch_ispra_data(station_id: int) -> tuple[str, dict]:
    base = "https://www.mareografico.it"
    session = requests.Session()
    session.headers.update({"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) Firefox/120.0"})

    session.get(base + "/", timeout=15)
    php_sess_id = session.cookies.get("PHPSESSID", "")

    session.cookies.set("A4IxScreenSize", "1920@1080@1@it")
    session.cookies.set(
        "MG" + php_sess_id,
        f"STAZ][1][{station_id}][0][][][][][][1][1",
        domain="www.mareografico.it",
        path="/"
    )

    response = session.get(base + "/it/stazioni.html", timeout=15)
    soup =  BeautifulSoup(response.text, "html.parser")
    table = soup.find("table", class_="last-data-table")

    raw_time = table.find("caption").get_text(strip=True)
    ts_valid = datetime.strptime(raw_time, "%d/%m/%Y %H:%M").strftime("%Y-%m-%dT%H:00")
    

    clean_data = {}
    for row in table.find_all("tr"):
        label = row.find("td", class_="last-data-label").get_text(strip=True)
        raw_val = row.find("td", class_="last-data-value").get_text(strip=True)
        if label in ISPRA_VAR_MAP:
            first_piece = raw_val.split()[0]
            if first_piece == "-":
                continue
            num = float(first_piece)
            var_name = ISPRA_VAR_MAP[label]
            if var_name == "wind_speed_10m":
                num = round(num* 3.6, 1)
            clean_data[var_name] = num
    print("Stazione letta: ", station_id, soup.find("title").get_text(strip=True))
    return ts_valid, clean_data


def save_ispra_to_db(ts_valid: str, data: dict, spot_id: int):
    ts_emission = datetime.now(timezone.utc).isoformat()
    with sqlite3.connect(path_db) as conn:
        cursor = conn.cursor()
        for variable, value in data.items():
            cursor.execute("""
                INSERT OR REPLACE INTO measures
                (ts_valid, ts_emission, spot_id, variable, depth_m, value, source, type)
                VALUES(?, ?, ?, ?, 0, ?, 'ispra', 'observation')
            """, (ts_valid, ts_emission, spot_id, variable, value))


cache = {}

for spot in SPOTS:
    spot_id = spot["id"]
    st_id = spot["ispra_station_id"]

    if st_id not in cache:
        try:
            cache[st_id] = fetch_ispra_data(st_id)
        except Exception as e:
            print(f"Si è verificato un errore...")
            continue

    ts_valid, data = cache[st_id]
    save_ispra_to_db(ts_valid, data, spot_id)
    download_at = datetime.now(ZoneInfo("Europe/Rome")).strftime("%Y-%m-%d %H:%M")
    print(f"Salvato spot {spot['name']}  |  ISPRA")

print(f"I dati sono stati scaricati alle {download_at} da ISPRA")
    




