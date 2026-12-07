import requests
import re
from bs4 import BeautifulSoup

base = "https://www.mareografico.it"
session = requests.Session()
session.headers.update({"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) Firefox/120.0"})

session.get(base + "/")
php_sess_id = session.cookies.get("PHPSESSID", "")

session.cookies.set("A4IxScreenSize", "1920@1080@1@it")
session.cookies.set("MG" + php_sess_id, "STAZ][4][0][0][][][][][][1][1")

response = session.get(base + "/it/stazioni.html")


# print("Lunghezza HTML:", len(response.text))
# print("ANZIO presente?", "ANZIO" in response.text)
# print("LIVELLO presente?", "LIVELLO" in response.text)

# print("Indice: ", idx)
# print(response.text[idx - 400 : idx + 2000])

soup = BeautifulSoup(response.text, "html.parser")
table = soup.find("table", class_="last-data-table")

caption = table.find("caption").get_text(strip=True)
print("Orario GMT:", caption)

for row in table.find_all("tr"):
    label = row.find("td", class_="last-data-label").get_text(strip=True)
    value = row.find("td", class_="last-data-value").get_text(strip=True)
    print(f"{label} -> {value}")

for opt in soup.select("#ids option"):
    print("Boa:", opt.get("value"), "->", opt.get_text(strip=True))

matches = re.findall(r"SetS\((\d+)[^>]*>([^<]+)", response.text)
print("Stazioni trovate:", matches)

for li in soup.select("[id^=St-]"):
    print(li.get("id"), "->", li.get_text(strip=True))




