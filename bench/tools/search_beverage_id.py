import json
from typing import Any, Dict
from .base_tool import BaseTool


class SearchBeverageID(BaseTool):
    @staticmethod
    def call(
        data: Dict[str, Any],
        date: str, # 2025-02-01
        city: str, # San Francisco
    ) -> str:

        beverage_data = data['beverage']
        if city not in beverage_data.keys():
            return f"Invalid city: {city}"

        beverage_info = beverage_data[city]
        
        return json.dumps(beverage_info)
        
    
    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "search_beverage_id",
                "description": "Search for beverage ID in a specific city on a specific date",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "date": {
                            "type": "string",
                            "description": "The date to search for beverages in YYYY-MM-DD format, such as '2025-02-01'."
                        },
                        "city": {
                            "type": "string",
                            "description": "The city to search for beverage, such as 'San Francisco'."
                        }
                    },
                    "required": ["date", "city"],
                },
            },
        }
        
    @staticmethod
    def get_output_example():
        raise NotImplementedError