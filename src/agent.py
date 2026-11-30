import ollama

def get_weather(city: str) -> str:
    return f'Weather in {city}: -1C'

def cel_to_fahr(temp: int) -> int:
    return temp * 1.8 + 32

MODEL="llama3.2:3b"

TOOLS=[
{
    "type": "function",
    "function": {
        "name": "get_weather",
        "description": "Get the current weather for a city",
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

prompt='What is the weather in Seattle, in fahrenheit?'

response=ollama.chat(
    model=MODEL,
    messages=[
        {"role": "system", "content": "Explain the weather in pirate speech. Use the get_weather function to get the temperature in a city and the cel_to_fahr function to convert it to fahrenheit, since get_weather returns celsius."},
        {"role": "user", "content": prompt}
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
            {"role": "system", "content": "Explain the weather in pirate speech. Use the get_weather function to get the temperature in a city and the cel_to_fahr function to convert it to fahrenheit, since get_weather returns celsius."},
            {"role": "tool", "tool_name": call.function.name, "content": result}
        ]
    )
    print(final.message.content)

else:
    print(response.message.content)
