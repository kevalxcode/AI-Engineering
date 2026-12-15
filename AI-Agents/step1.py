import os
import requests
from dotenv import load_dotenv
from rich import print as rprint

load_dotenv(override=True)

WEATHER_API_KEY = os.environ["WEATHER_API_KEY"]

response = requests.get(
    "https://api.weatherapi.com/v1/current.json",
    params={
        "key": WEATHER_API_KEY,
        "q": "Bhopal"
    },
    timeout=10
)

response.raise_for_status()

rprint(response.json())