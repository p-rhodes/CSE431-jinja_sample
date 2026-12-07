#Made by Parker Rhodes
#CSE431 Fundamentals of AI
#Final Project -> Weather Assistant AI Agent
#This version is intended to run on My macbook and connect to my home tower
#running the model by using tailscale

from ollama import Client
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

#store everything the user input into the text box
queries=[]

#establish a connection to the server running the llm at home
#fedora is an hostname provided by tailscale 
ollama_client=Client(host="http://100.117.163.7:11434")

#application home page logic
@app.route("/", methods=["GET", "POST"])
def home():

    #user input string
    query=''

    #optional forecast object from the nws api
    forecast=None 

    #if a post request, it means the user has clicked the 
    #'get forecast' button
    if request.method == "POST":

        #get the data from the page's textfield and clean white space
        query=request.form.get("query", "").strip()

        #If the textfield actually contained data
        if query:

            #store the contents of the text field (the user prompt)
            #not really necessary now, but it helped to get me started
            #by just storing user inputs
            queries.append(query)

            #give the user input to the llm to determine if it contains a city
            #and a tool needs to be called
            llm_response=ollama_client.chat(
                model=MODEL,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": query}
                ],
                tools=TOOLS
            )

            #if the llm attempted to call a tool
            if llm_response.message.tool_calls:

                #call is the tool that needs to be called, should be something '<get_weather>'
                call=llm_response.message.tool_calls[0]

                #args is an object that contains the city the user provided in their prompt
                args=call.function.arguments

                #city captures that into a local string, ex. city='Portland'
                city=args.get("city")

                #error response if the user did not provide a city
                if not city:
                    #change this eventually to an error response from the llm
                    raise ValueError(f'ERROR: llm missing city name for tool call')

                #forecast will be a json object containing the NWS data for the provided city
                forecast=get_weather(city)

                #use the provided forecast information as additional information,
                #and have the llm provide a description for the city the user provided
                description=ollama_client.chat(
                    model=MODEL,
                    messages=[
                        *llm_response.message.content,
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "tool", "tool_name": call.function.name, "content": f'JSON file containing forecast information on {city}'},
                        {"role": "user", "content": f'Provide a one paragraph description for {city}'},
                    ],
                ).message.content

                #render the home page with the llm description and nws data populated
                return render_template(
                    "weather_chat.html", 
                    query=f'Forecast for {city}',
                    forecast=forecast,
                    description=description
                )

    #else, it's a get request so just display the page without populating any data
    return render_template(
        "weather_chat.html", 
    )

#run the application!
if __name__ == "__main__":
    app.run(debug=True)
