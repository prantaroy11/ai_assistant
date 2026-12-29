from datetime import datetime
import json
import requests
from Utilities.utilities import log

def get_current_time():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def get_city_weather(city):
    url=f"https://wttr.in/{city}?format=3"
    response=requests.get(url,timeout=10)
    response.raise_for_status()
    return response.text

def get_city():
    return "Kolkata"

TOOLS=[
    {
        "type":"function",
        "function":{
            "name":"get_current_time",
            "description":"Get the current date and time in the format YYYY-MM-DD HH:MM:SS",
            "parameters":{
                "type":"object",
                "properties":{}
            }
        }
    },
    {
        "type":"function",
        "function":{
            "name":"get_city_weather",
            "description":"Get the current weather for a given city",
            "parameters":{
                "type":"object",
                "properties":{
                    "city":{
                        "type":"string",
                        "description":"The name of the city to get the weather for"
                    }
                },
                "required":["city"]
            }
        }
    },
    {
        "type":"function",
        "function":{
            "name":"get_city",
            "description":"Get the name of the city if the city is not provided by the user",
            "parameters":{
                "type":"object",
                "properties":{}
            }
        }
    }
]

FUNCTION_NAME_TO_FUNCTION_MAP={
    "get_current_time":get_current_time,
    "get_city_weather":get_city_weather,
    "get_city":get_city
}

def run_tool(tool_call):
    func_name=tool_call.function.name 
    func_arg={}

    try:
        func_arg=json.loads(tool_call.function.arguments)
        log(f"Calling function {func_name} with arguments: {func_arg}")
        fn=FUNCTION_NAME_TO_FUNCTION_MAP.get(func_name)
        result=fn(**func_arg)

    except Exception as e:
        result=f"Error calling function {func_name}: {str(e)}"
    
    log(f" Function {func_name} returned: {result}")
    return result