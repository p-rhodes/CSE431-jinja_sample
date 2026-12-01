#Made by Parker Rhodes

import requests
import json
from datetime import datetime, date, timedelta
from collections import defaultdict
from flask import Flask, render_template, request

#set app to use the current file name
app=Flask(__name__)

#these will be used to query only the last ten days from NOAA, as well as parse the NWS forecast JSON
#for today's temperatures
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
            print(queries)

    return render_template("weather_chat.html", query=query, forecast=forecast)

if __name__ == "__main__":
    app.run()
