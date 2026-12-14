import os
import sqlite3
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from config import SPOTS

# Define the dynamic path to the SQLite database file in the current directory
current_directory = os.path.dirname(os.path.abspath(__file__))
path_db = os.path.join(current_directory, "pesca.db")

# Display the list of available fishing spots from config.py
print("\n--- REGISTRA LA TUA CATTURA ---")
for spot in SPOTS:
    print(f"Spot {spot['id']} - {spot['name']}")


# Ask the user to select the spot ID
spot_id = int(input("\nInserisci il numero dello spot: ").strip())

# Ask for the local Italian date/time, defaulting to the current time if left blank
raw_time = input("Data e ora italiana (YYYY-MM-DD HH:MM) [Invio per adesso]: ").strip()
rome_tz = ZoneInfo("Europe/Rome")

if raw_time == "":
    dt_local = datetime.now(rome_tz)
else:
    dt_local = datetime.strptime(raw_time, "%Y-%m-%d %H:%M").replace(tzinfo=rome_tz)

# Format the timestamp both for human-readable local display and UTC hourly database matching
catch_time_local = dt_local.strftime("%Y-%m-%d %H:%M")
catch_time_utc = dt_local.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:00")

# Collect catch details from user input
species = input("Razza di pesce pescata: ").strip()
technique = input("Tipo di pesca utilizzata: ").strip()
notes = input("Ulteriori informazioni/annotazioni: ").strip()

# Save the new catch record into the database while enforcing foreign key constraints
with sqlite3.connect(path_db) as conn:
    conn.execute("PRAGMA foreign_keys = ON;")
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO catches (spot_id, catch_time_utc, catch_time_local, species, technique, notes)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (spot_id, catch_time_utc, catch_time_local, species, technique, notes))

    print(f"\nUscita salvata con successo!\nSpecie: {species}  -  Catturato alle: {catch_time_local}!")

