import json
from typing import Any, Dict
from .base_tool import BaseTool


class RequestRide(BaseTool):
    @staticmethod
    def call(
        data: Dict[str, Any],
        city: str,  # San Francisco
        origin: str,  # 28 Market Street
        destination: str,  # 34 Pine Street
    ) -> str:
        ride_info = {
            # "city": city,
            # "origin": origin,
            # "destination": destination,
            "request_status": "success"
        }
        return json.dumps(ride_info)
        
    
    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "request_ride",
                "description": "Request a ride from origin to destination in a specific city",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "city": {
                            "type": "string",
                            "description": "The city where the ride is requested, such as 'San Francisco'."
                        },
                        "origin": {
                            "type": "string",
                            "description": "The pickup location, such as '28 Market Street'."
                        },
                        "destination": {
                            "type": "string",
                            "description": "The drop-off location, such as '34 Pine Street'."
                        }
                    },
                    "required": ["city", "origin", "destination"],
                },
            },
        }
        
    @staticmethod
    def get_output_example():
        return json.dumps({"request_status": "success"})