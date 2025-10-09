import json
from typing import Any, Dict
from .base_tool import BaseTool


class GetBusEta(BaseTool):
    @staticmethod
    def call(
        data: Dict[str, Any],
        city: str,  # San Francisco
        route_number: str,  # 327
        location: str,  # 28 Market Street
        current_time: str,  # 08:03
    ) -> str:
        ## here current_item = 08:00, reutrn 08:05
        bus_data = data["bus"]
        if city not in bus_data.keys():
            return f"Error: Invalid city {city}"
        city_bus_data = bus_data[city]

        if location not in city_bus_data:
            return f"Error: Invalid location {location}"
        location_data = city_bus_data[location]

        bus_info = None
        for destination, info in location_data.items():
            if info["bus"] == route_number:
                bus_info = info
                break
        
        if bus_info is None:
            return f"Error: Invalid route_number {route_number}"
    
        interval_str = bus_info["interval"]
        interval_minutes = int(interval_str.split()[0])
        
        current_hour, current_minute = map(int, current_time.split(':'))
        
        # calculate next bus time
        current_hour_start = current_hour * 60
        next_time_minutes = None
        time_in_hour = current_minute
        
        # find next bus
        next_bus_minute = ((time_in_hour // interval_minutes) + 1) * interval_minutes
        
        if next_bus_minute < 60:
            # current hour
            next_time_minutes = current_hour_start + next_bus_minute
        else:
            # next hour
            next_time_minutes = (current_hour + 1) * 60
        
        next_hour = next_time_minutes // 60
        next_minute = next_time_minutes % 60
        next_time = f"{next_hour:02d}:{next_minute:02d}"
        
        schedule_info = {
            "next_bus_eta": next_time
        }

        return json.dumps(schedule_info)
        
    
    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "get_bus_eta",
                "description": "Get the next bus arrival time (ETA) for a specific route at a given location",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "city": {
                            "type": "string",
                            "description": "The city where the bus operates, such as 'San Francisco'."
                        },
                        "route_number": {
                            "type": "string",
                            "description": "The bus route number, such as '327'."
                        },
                        "location": {
                            "type": "string",
                            "description": "The bus stop location, such as '28 Market Street'."
                        },
                        "current_time": {
                            "type": "string",
                            "description": "The current time in HH:MM format, such as '08:03'."
                        }
                    },
                    "required": ["city", "route_number", "location", "current_time"],
                },
            },
        }
    
    @staticmethod
    def get_output_example():
        return json.dumps({"next_bus_eta": "10:10"})