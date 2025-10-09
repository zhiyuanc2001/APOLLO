import json
from typing import Any, Dict
from .base_tool import BaseTool


class SearchFlight(BaseTool):
    @staticmethod
    def call(
        data: Dict[str, Any],
        date: str,  # 2025-04-01
        origin: str, # San Francisco
        destination: str, # New York
    ) -> str:

        flight_data = data["flight"]
        fligth_info = []
        
        for flight in flight_data.values():
            flight_ori, flight_des = flight["origin"], flight["destination"]
            if flight_ori == origin and flight_des == destination:
                fligth_info.append({k: v for k, v in flight.items() if k not in ["origin", "destination"]})
                
        return json.dumps(fligth_info)
        
    
    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "search_flight",
                "description": "Search for flights from origin to destination on a specific date",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "date": {
                            "type": "string",
                            "description": "The departure date in YYYY-MM-DD format, such as '2025-04-01'."
                        },
                        "origin": {
                            "type": "string",
                            "description": "The departure city, such as 'San Francisco'."
                        },
                        "destination": {
                            "type": "string",
                            "description": "The arrival city, such as 'New York'."
                        }
                    },
                    "required": ["date", "origin", "destination"],
                },
            },
        }
    
    @staticmethod
    def get_output_example():
        flight_example = [
            {
                "flight_id": "FL2824",
                "origin": "San Francisco",
                "destination": "Seattle",
                "flight_type": "connecting",
                "cabin": "basic_economy"
            }
        ]
        return json.dumps(flight_example)