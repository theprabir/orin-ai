import requests
import json
from pathlib import Path

CONFIG_PATH = Path(__file__).resolve().parent.parent / "config" / "api_keys.json"

def get_current_city() -> str:
    try:
        with open(CONFIG_PATH, "r") as f:
            data = json.load(f)
        return data.get("location", "")
    except Exception:
        return ""

def weather_action(parameters: dict) -> str:
    city = parameters.get("city", "").strip()

    # if no city given, detect from IP
    if not city:
        city = get_current_city()
        if not city:
            return "Couldn't detect your location. Please specify a city name."
        location_note = f"your location ({city.title()})"
    else:
        location_note = city.title()

    try:
        url = f"https://wttr.in/{city}?format=j1"
        response = requests.get(url, timeout=10)
        data = response.json()

        current = data["current_condition"][0]

        temp_c      = current["temp_C"]
        feels_like  = current["FeelsLikeC"]
        humidity    = current["humidity"]
        description = current["weatherDesc"][0]["value"]
        wind_kmph   = current["windspeedKmph"]

        return (
            f"Weather in {location_note}: {description}. "
            f"Temperature is {temp_c}°C, feels like {feels_like}°C. "
            f"Humidity is {humidity}%, wind speed {wind_kmph} km/h."
        )

    except requests.exceptions.ConnectionError:
        return "No internet connection. Can't fetch weather."
    except KeyError:
        return f"Couldn't find weather data for {city}. Check the city name."
    except Exception as e:
        return f"Weather fetch failed: {str(e)}"