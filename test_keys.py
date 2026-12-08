import os
from dotenv import load_dotenv
load_dotenv()

for key in ["GROQ_API_KEY","OPEN_WEATHER_API_KEY","TAVILY_API_KEY"]:
    value = os.getenv(key)
    print(key,"->","FOUND" if value else "MISSING")

#Test weather API directly

import requests
r = requests.get("https://api.openweathermap.org/data/2.5/weather",
                 params={"q": "London", "appid": os.getenv("OPEN_WEATHER_API_KEY"), "units": "metric"},
                 timeout=10)
print("Weather status:", r.status_code)