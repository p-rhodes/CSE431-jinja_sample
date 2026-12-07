#THIS IS A ROUGH DRAFT SCRIPT I MADE WHILE TESTING IDEAS
#I LEFT IT HERE TO SHOW SOME OF THE ITERATIONS
#THE PROJECT WENT THROUGH -- Parker

import ollama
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
        forecast=forecast.json()

        periods=forecast["properties"]["periods"]
        matching_period=next(
            (
                period for period in periods
                if period["startTime"][:10] == today.isoformat()
                    and period["isDaytime"] is True
            ),
            None,
        )

        if matching_period:
            temperature=int(matching_period["temperature"])
            return f'Current weather in {city} is {temperature}F'
        else:
            return f'ERROR: Could not determine the current weather in {city}'
    else:
        return f'ERROR: Could not determine the current weather in {city}'
    
MODEL="llama3.2:3b"

TOOLS=[
{
    "type": "function",
    "function": {
        "name": "get_weather",
        "description": "Get the current weather for a city, or an error message if no weather is returned",
        "parameters": {
            "type": "object",
            "properties": {"city": {"type": "string"}},
            "required": ["city"]
        }
    }
},

{
    "type": "function",
    "function": {
        "name": "cel_to_fahr",
        "description": "Convert degrees in Celsius to degrees in Fahrenheit",
        "parameters": {
            "type": "object",
            "properties": {"temp": {"type": "int"}},
            "required": ["temp"]
        }
    }
}]

SYSTEM_PROMPT=''

user_city=input('Ask me for the weather in a city: ')

response=ollama.chat(
    model=MODEL,
    messages=[
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_city}
    ],
    tools=TOOLS
)

if response.message.tool_calls:
    call=response.message.tool_calls[0]
    args=call.function.arguments
    city=args.get("city")
    if not city:
        raise ValueError(f'Tool call is missing \'city\': {args}')
    result=get_weather(city)

    final=ollama.chat(
        model=MODEL,
        messages=[
            *response.message.content,
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "tool", "tool_name": call.function.name, "content": result}
        ]
    )
    print(final.message.content)

else:
    print(response.message.content)
