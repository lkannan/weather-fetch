import requests
from rich import print as rprint
import sys


def get_coords(city: str):
    r = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": city, "count": 1},
    )
    res = r.json()["results"][0]
    return res["latitude"], res["longitude"], res["name"]


def get_weather(lat, lon):
    r = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={"latitude": lat, "longitude": lon, "current_weather": True},
    )
    return r.json()["current_weather"]


city = sys.argv[1] if len(sys.argv) > 1 else "Bangalore"
lat, lon, name = get_coords(city)
w = get_weather(lat, lon)
rprint(
    f"[bold]{name}[/bold]: [cyan]{w['temperature']}°C[/cyan], windspeed {w['windspeed']} km/h"
)
