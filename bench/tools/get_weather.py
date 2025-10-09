import json
from typing import Any, Dict
from .base_tool import BaseTool


class GetWeather(BaseTool):
    @staticmethod
    def call(
        data: Dict[str, Any],
        city: str,  # San Francisco
        date: str,  # 2025-03-01
    ) -> str:
        weather_data = data["weather"]
        if city not in weather_data.keys():
            return f"Error: Invalid city: {city}"
        
        city_weather_data = weather_data[city]
        
        if date not in city_weather_data.keys():
            return f"Error: Invalid date: {date}"
        
        weather = city_weather_data[date]
        weather_info = {
            # "city": city,
            # "date": date,
            "weather": weather
        }
        
        return json.dumps(weather_info)
        
    
    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "get_weather",
                "description": "Get weather information for a specific city and date",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "city": {
                            "type": "string",
                            "description": "The city to get weather for, such as 'San Francisco'."
                        },
                        "date": {
                            "type": "string",
                            "description": "The date to get weather for in YYYY-MM-DD format, such as '2025-03-01'."
                        }
                    },
                    "required": ["city", "date"],
                },
            },
        }
    
    @staticmethod
    def get_output_example():
        return json.dumps({"weather": "sunny"})