import json
from typing import Any, Dict
from .base_tool import BaseTool


class SearchHotel(BaseTool):
    @staticmethod
    def call(
        data: Dict[str, Any],
        date: str,  # 2025-04-01
        city: str, # San Francisco
    ) -> str:
        ##  date should be judged by LLM
        hotel_data = data["hotel"]
        hotel_info = []
        for ht_data in hotel_data.values():
            if ht_data["city"] == city:
                hotel_info.append({k: v for k, v in ht_data.items() if k != "city"})
                
        return json.dumps(hotel_info)
        
    
    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "search_hotel",
                "description": "Search for hotels in a specific city on a specific date",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "date": {
                            "type": "string",
                            "description": "The check-in date in YYYY-MM-DD format, such as '2025-04-01'."
                        },
                        "city": {
                            "type": "string",
                            "description": "The city to search for hotels, such as 'San Francisco'."
                        }
                    },
                    "required": ["date", "city"],
                },
            },
        }
    
    @staticmethod
    def get_output_example():
        hotel_example = [
            {
                "hotel_id": "HT328",
                "accommodation_type": "chain_hotel",
                "category": "economy",
            }
        ]
        return json.dumps(hotel_example)