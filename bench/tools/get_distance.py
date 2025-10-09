import json
from typing import Any, Dict
from .base_tool import BaseTool


class GetDistance(BaseTool):
    @staticmethod
    def call(
        data: Dict[str, Any],
        city: str,  # San Francisco
        location_1: str, # 28 Market Street
        location_2: str, # 34 Pine Street
    ) -> str:
        distance_data = data["distance"]
        if city not in distance_data.keys():
            return f"Error: Invalid city {city}"
        
        city_distance_data: dict = distance_data[city]
        if location_1 not in city_distance_data.keys():
            return f"Error: Invalid location: {location_1}"
        
        if location_2 not in city_distance_data[location_1].keys():
            return f"Error: Invalid location: {location_2}"
        
        distance = city_distance_data[location_1][location_2]
        
        distance_info = {
            # "location_1": location_1,
            # "location_2": location_2,
            "distance": distance
        }
        
        return json.dumps(distance_info)
        
    
    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "get_distance",
                "description": "Get the distance between two locations in a specific city",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "city": {
                            "type": "string",
                            "description": "The city where the locations are, such as 'San Francisco'."
                        },
                        "location_1": {
                            "type": "string",
                            "description": "The first location address, such as '28 Market Street'."
                        },
                        "location_2": {
                            "type": "string",
                            "description": "The second location address, such as '34 Pine Street'."
                        }
                    },
                    "required": ["city", "location_1", "location_2"],
                },
            },
        }
    
    @staticmethod
    def get_output_example():
        return json.dumps({"distance": "3.8 km"})