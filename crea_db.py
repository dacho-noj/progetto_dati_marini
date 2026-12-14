# crea_db.py is the file responsible to create/connect to database, creating/modifying tables, inserting new spots or mesuares

import sqlite3
from config import SPOTS

# Connect or create to database
conn = sqlite3.connect("pesca.db")
cursor = conn.cursor()

#Creates table spots if not already there
#You can find every spot attributes here
cursor.execute("""
    CREATE TABLE IF NOT EXISTS spots (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        longitude REAL NOT NULL,
        latitude REAL NOT NULL,
        coastline_orientation INTEGER
        )
    """)
    # name = name of the spot ( 'Ostia', 'Torvaianica', 'Anzio', )
    # longitude and latitude = general location of the spot, API gets its values based on these values ( ex. 12.54, 45.98)
    #coastline_orientation = I have really no idea



#Create table measures spots if not already there
#You can find every spot attributes here
cursor.execute("""
    CREATE TABLE IF NOT EXISTS measures (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ts_valid TEXT NOT NULL,
        ts_emission TEXT NOT NULL,
        spot_id INTEGER NOT NULL,
        variable TEXT NOT NULL,
        depth_m REAL DEFAULT 0,
        value REAL,
        source TEXT NOT NULL,
        type TEXT NOT NULL,
        UNIQUE(ts_valid, spot_id, variable, depth_m, source)
        )
    """)
    #ts_valid = timestamp_valid, time where the data was valid or searched ( conditions and measures change in time )
    #ts_emission = timestamp_emission, when data was created 
    #spot_id = ID of the spot with measures where taken
    #variable = name of the variables we get, those are the attributes found in MARINE_VARIABLES and WEATHER_VARIABLES inside config.py
    #depth_m = general depth of the location
    #value = will measure the value for every variable
    #source = source of the datas, like "open-meteo" ( principal company where we take data from )
    #type = origin type for the data 



cursor.execute("""
    CREATE TABLE IF NOT EXISTS catches (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        spot_id INTEGER NOT NULL,
        catch_time_utc TEXT NOT NULL,
        catch_time_local TEXT NOT NULL,
        species TEXT NOT NULL,
        technique TEXT,
        notes TEXT,
        FOREIGN KEY (spot_id) REFERENCES spots(id)
    )
""")



#Query to save new spots, will ignore spots already created ( to avoid creating exact duplicates )
for spot in SPOTS:
    cursor.execute("""
        INSERT OR IGNORE INTO spots (id, name, longitude, latitude, coastline_orientation)
        VALUES(?, ?, ?, ?, ?)""",
        (spot["id"], spot["name"], spot["longitude"], spot["latitude"], spot["coastline_orientation"])
        
    )

#Query to show every spot created, just to check everything's right
cursor.execute("SELECT * FROM spots")
print(cursor.fetchall())

conn.commit()
conn.close()