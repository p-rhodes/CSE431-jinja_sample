#Made by Parker Rhodes

#This is the version of get_weather that gets utilized as a tool for the agent

import requests
import ssl
import certifi
import geopy.geocoders
from geopy.geocoders import Nominatim
from datetime import datetime, date

def get_weather(city: str) -> str:
    #take in a city name as a string, and return a string containing the NWS JSON data
    #for the provided city

    #create a custom ssl context which allows the mac to be able to query
    #geopy -- it broke on mac otherwise
    geopy.geocoders.options.default_ssl_context=ssl.create_default_context(
        cafile=certifi.where()
    )

    #provide necessary information to both the NWS api and the Geopy api
    USER_AGENT="CSE431-Weather-App-Clark-College (p.rhodes@students.clark.edu)"
    HEADERS = {"User-Agent": USER_AGENT}

    #geolocator is an object that converts city names as strings into gps coordinates
    #I believe it calls their api under the hood, hence why it still requires a user_agent entry
    geolocator=Nominatim(user_agent=USER_AGENT)

    #get a coordinate object based on the city name provided by the llm when calling this tool
    city_gps=geolocator.geocode(f"{city}, USA")

    #if the geolocator successfully provided coordinates
    if city_gps:

        #than we can use those coordinates for the NWS api lookup
        point=requests.get(
            f"https://api.weather.gov/points/{city_gps.latitude},{city_gps.longitude}",
            headers=HEADERS, 
            timeout=10 
        )

        #the nws api returns a json with forecast links provided for given coordinates
        point.raise_for_status()
        point=point.json()
        
        #use the embedded link to call the NWS api for the actual forecast data
        #that we will return
        forecast=requests.get(
            point["properties"]["forecast"],
            headers=HEADERS,
            timeout=10
        )

        #convert it to a JSON string and return it!
        forecast.raise_for_status()
        return forecast.json()
