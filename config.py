# File config.py, creates datas to load inside the database

# SPOTS is a list of beach spots ( latitude and longitude refers to a position in the sea, not on the beach )
# You can add more sposts if needed, just remember to push them in the database with cursor.execute ( query ready in crea_db.py )
SPOTS = [
    {
        "id": 1,
        "name": "Torvaianica",
        "latitude": 41.63,
        "longitude": 12.43,
        "coastline_orientation": 228,
        "ispra_station_id" : 34
    },
    {
        "id": 2,
        "name": "Marina di Ardea",
        "latitude": 41.55,
        "longitude": 12.51,
        "coastline_orientation": 225,
        "ispra_station_id" : 34
    },
    {
        "id": 3,
        "name": "Anzio",
        "latitude": 41.44,
        "longitude": 12.62,
        "coastline_orientation": 215,
        "ispra_station_id" : 34
    },
    {
        "id": 4,
        "name": "Nettuno",
        "latitude": 41.45,
        "longitude": 12.66,
        "coastline_orientation": 200,
        "ispra_station_id" : 34
    },
    {
        "id": 5,
        "name": "Idroscalo di Ostia",
        "latitude": 41.73,
        "longitude": 12.20,
        "coastline_orientation": 255,
        "ispra_station_id": 17
    },
    {
        "id": 6,
        "name": "Fregene",
        "latitude": 41.85,
        "longitude": 12.18,
        "coastline_orientation": 250,
        "ispra_station_id": 17
    }
]


# Variables for every spot, database has "variables" and save the variables down below for each row
#MARINE VARIABLES are found from a single api, relative to data for waves and water temperature
MARINE_VARIABLES = [
    "wave_height",
    "wave_period",
    "wave_direction",
    "sea_surface_temperature"
]

#WEATHER VARIABLES are found in another apir, relative to data for external weather, such general temperature, wind, rain, clouds and also pressure
WEATHER_VARIABLES = [
    "temperature_2m",
    "precipitation",
    "cloud_cover",
    "pressure_msl",
    "wind_speed_10m",
    "wind_direction_10m",
    "wind_gusts_10m",
]