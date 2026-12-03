#Made by Parker Rhodes

import ollama
import requests
import json
from datetime import datetime, date, timedelta
from collections import defaultdict
from flask import Flask, render_template, request
from src.tools import get_weather

#select which model for ollama to use (will break if not running on contacted server)
MODEL='llama3.2:3b'

#tools for the llm to use
TOOLS=[
{
    "type": "function",
    "function": {
        "name": "get_weather",
        "description": "Get the current weather for a provided city",
        "parameters": {
            "type": "object",
            "properties": {"city": {"type": "string"}},
            "required": ["city"]
        }
    }
},
]

#provided to the llm in each call
SYSTEM_PROMPT='''
When giving responses, keep things human readable. Do not display raw data.
Do not prompt the user with additional questions.
'''

#set app to use the current file name
app=Flask(__name__)

#currently unused -> useful for parsing the nws forecast object
#to get info for today
today=date.today()

#store everything the user input into the text box
queries=[]

#application home page logic
@app.route("/", methods=["GET", "POST"])
def home():
    #user input string
    query=''
    #optional forecast object from the nws api
    forecast=None 

    if request.method == "POST":
        query=request.form.get("query", "").strip()
        if query:
            queries.append(query)

            #use that query and the set the forecast object here
            llm_response=ollama.chat(
                model=MODEL,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": query}
                ],
                tools=TOOLS
            )

            #if the llm attempted to call a tool
            if llm_response.message.tool_calls:
                call=llm_response.message.tool_calls[0]
                args=call.function.arguments
                city=args.get("city")

                if not city:
                    #change this eventually to an error response from the llm
                    raise ValueError(f'ERROR: llm missing city name for tool call')

                forecast=get_weather(city)

                description=ollama.chat(
                    model=MODEL,
                    messages=[
                        *llm_response.message.content,
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "tool", "tool_name": call.function.name, "content": f'JSON file containing forecast information on {city}'},
                        {"role": "user", "content": f'Provide a one paragraph description for {city}'},
                    ],
                ).message.content

                return render_template(
                    "weather_chat.html", 
                    query=f'Forecast for {city}',
                    forecast=forecast,
                    description=description
                )

    return render_template(
        "weather_chat.html", 
    )

if __name__ == "__main__":
    app.run(debug=True)
