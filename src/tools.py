import requests
from geopy.geocoders import Nominatim
from datetime import datetime, date

def get_weather(city: str) -> str:
    USER_AGENT="CSE431-Weather-App-Clark-College (p.rhodes@students.clark.edu)"
    HEADERS = {"User-Agent": USER_AGENT}

    today=date.today()

    geolocator=Nominatim(user_agent=USER_AGENT)
    city_gps=geolocator.geocode(f"{city}, USA")

    if city_gps:
        point=requests.get(
            f"https://api.weather.gov/points/{city_gps.latitude},{city_gps.longitude}",
            headers=HEADERS, 
            timeout=10 
        )

        point.raise_for_status()
        point=point.json()
        
        forecast=requests.get(
            point["properties"]["forecast"],
            headers=HEADERS,
            timeout=10
        )

        forecast.raise_for_status()
        return forecast.json()
