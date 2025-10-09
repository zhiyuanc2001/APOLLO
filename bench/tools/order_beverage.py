import json
from typing import Any, Dict
from .base_tool import BaseTool


class OrderBeverage(BaseTool):
    @staticmethod
    def call(
        data: Dict[str, Any],
        beverage_id: str, # BE031
        ice_level: str,  # ["regular", "less_ice", "room_temperature"]
        sugar_level: str, # ["regular", "less_sugar", "no_sugar"]
    ) -> str:

        order_info = {"order_status": "success"}
        
        return json.dumps(order_info)
        
    
    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "order_beverage",
                "description": "Order a beverage with specified beverage ID, ice level and sugar level",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "beverage_id": {
                            "type": "string",
                            "description": "The beverage ID to order, such as 'BE031'."
                        },
                        "ice_level": {
                            "type": "string",
                            "description": "The ice level preference.",
                            "enum": ["regular", "less_ice", "room_temperature"]
                        },
                        "sugar_level": {
                            "type": "string",
                            "description": "The sugar level preference.",
                            "enum": ["regular", "less_sugar", "no_sugar"]
                        }
                    },
                    "required": ["beverage_id", "ice_level", "sugar_level"],
                },
            },
        }
            
    @staticmethod
    def get_output_example():
        return json.dumps({"order_status": "success"})