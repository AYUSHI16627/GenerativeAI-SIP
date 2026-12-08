import requests

url = "https://api.open-meteo.com/v1/forecast?latitude=22.72&longitude=75.86&current_weather=true"                                                                                                  

response = requests.get(url, timeout=10)

if response.status_code == 200:
    data = response.json()

    print("Temperature:", data["current_weather"]["temperature"])
    print("Wind Speed:", data["current_weather"]["windspeed"])
    print("Weather Code:", data["current_weather"]["weathercode"])

else:
    print("request failed")