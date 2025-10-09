import json
import os
from typing import Any

FOLDER_PATH = os.path.dirname(__file__)

def load_json_data(file_path):
    with open(os.path.join(FOLDER_PATH, file_path), 'r', encoding='utf-8') as rf:
        data = json.load(rf)
    return data


def load_database() -> dict[str, Any]:
    ## commute
    weather_weekends = load_json_data('weather_weekends.json')
    weather_workdays = load_json_data('weather_workdays.json')
    weather = {}
    cities = list(weather_weekends.keys())
    for city in cities:
        weather[city] = {**weather_weekends[city], **weather_workdays[city]}
    distance = load_json_data('distance.json')
    bus = load_json_data('bus.json')
    
    ## travel
    hotel = load_json_data('hotel.json')
    flight = load_json_data('flight.json')
    
    ## entertainment
    music = load_json_data('music.json')
    movie = load_json_data('movie.json')
    
    ## food
    beverage = load_json_data('beverage.json')
    
    ## user_info
    user_info = load_json_data('user_info.json')

    return {"user_info": user_info,
        "weather": weather, "distance": distance, "bus": bus,
        "hotel": hotel, "flight": flight,
        "music": music, "movie": movie,
        "beverage": beverage
    }


if __name__ == "__main__":
    dd = load_database()
    print(dd["weather"]["San Francisco"])