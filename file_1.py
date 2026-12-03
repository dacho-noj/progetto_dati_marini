import requests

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



for i in range(len(h["time"])):
    for var in variabili:
        print(f"Data e ora: {h['time'][i]}  |  {var}  |  {h[var][i]}")






