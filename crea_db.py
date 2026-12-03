import sqlite3
from config import SPOTS

conn = sqlite3.connect("pesca.db")
cursor = conn.cursor()
cursor.execute("""
    CREATE TABLE IF NOT EXISTS spots (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        longitude REAL NOT NULL,
        latitude REAL NOT NULL,
        coastline_orientation INTEGER
        )
    """)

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

# cursor.execute("""
#     INSERT OR IGNORE INTO spots (name, longitude, latitude, coastline_orientation)
#         VALUES(?, ?, ?, ?)""",
#         ("Ostia", 12.20, 41.65, 250)
#     )
# cursor.execute("SELECT * FROM spots")

for spot in SPOTS:
    cursor.execute("""
        INSERT OR IGNORE INTO spots (id, name, longitude, latitude, coastline_orientation)
        VALUES(?, ?, ?, ?, ?)""",
        (spot["id"], spot["name"], spot["longitude"], spot["latitude"], spot["coastline_orientation"])
        
    )

cursor.execute("SELECT * FROM spots")
print(cursor.fetchall())

conn.commit()
conn.close()