from datetime import datetime
import requests

def get_current_time():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def get_city_weather(city):
    url=f"https://wttr.in/{city}?format=3"
    return requests.get(url,timeout=10).text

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
                }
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