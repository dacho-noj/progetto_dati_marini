import os 
import sqlite3 

# Define the dynamic path to the SQLite database file in the current directory
current_directory = os.path.dirname(os.path.abspath(__file__))
path_db = os.path.join(current_directory, "pesca.db")

# Fetch weather/marine variables for a specific spot, UTC timestamp, and data source ('open-meteo' or 'ispra')
def get_measures_at_time(spot_id: int, ts_valid: str, source: str) -> dict:
    with sqlite3.connect(path_db) as conn:
        cursor = conn.cursor()
        cursor.execute(""" 
            SELECT variable, value
            FROM measures
            WHERE spot_id = ? AND ts_valid = ? AND source = ?
        """, (spot_id, ts_valid, source))
        # Convert the list of (variable, value) tuples into a dictionary for easy lookup
        return dict(cursor.fetchall())


# Rank all fishing spots by the number of catches for a given fish species (case-insensitive)
def get_best_spot(species_name: str):
    with sqlite3.connect(path_db) as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT s.name, COUNT(c.id)
            FROM catches c
            JOIN spots s ON c.spot_id = s.id
            WHERE LOWER(c.species) = LOWER(?)
            GROUP BY s.name
            ORDER BY COUNT(c.id) DESC
        """, (species_name,))
        rows = cursor.fetchall()

    # Display the ranking table or a fallback message if no catches match the species
    print(f"\n--- CLASSIFICA SPOT PER: {species_name.upper()} ---")
    if not rows:
        print("Nessuna cattura registrata per questa specie.")
    else:
        for spot_name, total in rows:
            print(f"    - {spot_name}: {total} catture")


# Retrieve all logged catches joined with spot names, ordered from newest to oldest
with sqlite3.connect(path_db) as conn:
    cursor = conn.cursor()
    cursor.execute("""
        SELECT c.id, s.name, c.spot_id, c.catch_time_utc, c.catch_time_local, c.species, c.technique, c.notes  
        FROM catches c
        JOIN spots s ON c.spot_id = s.id
        ORDER BY c.catch_time_utc DESC
    """)
    catches = cursor.fetchall()

print(f"\n--- DIARIO DELLE CATTURE  |  ({len(catches)} uscite registrate) ---")

# Loop through each catch and cross-reference it with Open-Meteo and ISPRA conditions at that exact hour
for catch in catches:
    c_id, spot_name, spot_id, time_utc, time_local, species, technique, notes = catch
    meteo = get_measures_at_time(spot_id, time_utc, "open-meteo")
    ispra = get_measures_at_time(spot_id, time_utc, "ispra")

    # Print catch details along with forecast and real-time sensor readings (using 'N/D' if missing)
    print(f"#{c_id} | {time_local} | {spot_name} | {species} ({technique}) - Note: {notes}")
    print(f"   Open-Meteo -> Onda: {meteo.get('wave_height', 'N/D')}m (Periodo: {meteo.get('wave_period', 'N/D')}s) | Vento: {meteo.get('wind_speed_10m', 'N/D')} km/h | Press: {meteo.get('pressure_msl', 'N/D')} hPa")
    print(f"   Reale ISPRA -> Marea: {ispra.get('water_level', 'N/D')}m | Acqua: {ispra.get('sea_surface_temperature', 'N/D')}°C | Vento reale: {ispra.get('wind_speed_10m', 'N/D')} km/h\n")


# Ask the user for a target species and display the best spots for it
target_species = input("Quale specie vuoi analizzare? ").strip()
get_best_spot(target_species)
