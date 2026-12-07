# Parker Rhodes | CSE431 Fundamentals of AI | Final Project
## USA Cities Weather Agent Assistant

### How to Setup the LLM locally (On Fedora 45):
1. Install the ollama service to your machine with **sudo curl -fsSL https://ollama.com/install.sh | sh**
2. Download the model you will use for the service. I used llama3.2:3b, so **sudo ollama pull llama3.2:3b**
3. I prefer to only let the service run when I manually start and stop it:
    - To start: **sudo systemctl start ollama**
    - To Stop: **sudo systemctl stop ollama**
    - To Check: **systemctl status ollama**
    - To Enable on System Boot: **systemctl enable --now ollama**
4. Once **systemctl status ollama** shows that the service is active, you may proceed and the application should 
   be able to make api calls to the local model via the ollama python library with minimal configuration

### How to Setup the App:
1. I recommend running within a virtual environment. I am on Linux so I used **python3 -m venv .venv** to create said environment 
   from within the project root directory
2. To activate the virtual environment, again in Linux, use **source .venv/bin/activate**
3. Now, you can install the dependencies without conflicting with existing python installations. Install them with **pip install -r requirements**
4. Once the requirements successfully install, you should be able to use **python3 \_\_main\_\_.py** to start the webapp
5. Connect to the app (localhost only for now) by connecting to **http://127.0.0.1:5000**

### What it Does:
The home page's text field is plugged into an AI weather assistant agent. When the user provides an input such as **What's the weather in Seattle?**, the text will
get sent to the local LLM model which will recognize which city the user has asked about (Seattle). The llm will then decide to use the get\_weather tool that it
has access to, which will first convert the city name into gps coordinates and then use those coordinates to get current weather information from the NWS api.
The llm will also generate a one paragraph description of the city the user asked about. Once this is all complete, both the current forecast information as well
as the llm's city description will be displayed to the user.

### Remaining Limitations:
The biggest limitation now is just usability and error correction. Right now the application is very finnicky and requires everything to be configured properly
ahead of time. Ideally, I would automate many of the setup processes involved with running the application. For example, have a script that checks if the ollama
service is even running and trigger it if needed. Currently the app will crash if the service is not running on the contacted server.

The app also is only available via localhost, but with the ollama python library it is very simple to configure the script to connect to some url other than localhost

### AI Use:
Anthropic Claude AI assistance was used to generate the HTML files within the **templates** directory. Minimal queries to **duck.ai**, often using GPT Luna, were also
occasionally used with syntax questions regarding Jinja or on the specifics of using either the NWS or NOAA APIs. All Python implementations were written by me.
For the additions & other changes made for the extensions for the final project, Claude Sonnet 5.5 was used to modify my homepage html file so that it instead
accepted a textfield and had space for the llm's description of whichever city the user provides. Duck.ai was again used to lookup options for converting
city names into coordinates and ultimately led to the discovery of the geopy library. Additionally, it was used to ask syntax questions or how to achieve certain
boilerplate actions via the ollama python library.

### Useful Project Links:
- **https://www.weather.gov/documentation/services-web-api**
- **https://github.com/geopy/geopy**
- **https://ollama.com/**
