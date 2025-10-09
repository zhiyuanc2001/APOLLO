import json
from typing import Any, Dict
from .base_tool import BaseTool


class OrderFoodDelivery(BaseTool):
    @staticmethod
    def call(
        data: Dict[str, Any],
        food_category: str,  # hot_pot
        delivery_address: str, # 234 Lake Eola Park
        delivery_speed: str, # ['standard', 'express']
        need_cutlery: str,  # ["yes", "no"]
    ) -> str:
        if delivery_speed not in ["standard", "express"]:
            return f"Error: Invalid delivery_speed: {delivery_speed}"
        
        if need_cutlery not in ["yes", "no"]:
            return f"Error: Invalid need_cutlery: {need_cutlery}"
        
        book_info = {"order_status": "success"}
        return json.dumps(book_info)
        
    
    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "order_food_delivery",
                "description": "Order food delivery with specified food category, delivery address, speed and cutlery option",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "food_category": {
                            "type": "string",
                            "description": "The category of food to order, such as 'hot_pot', 'japanese_cuisine', 'light_meal', 'pizza'."
                        },
                        "delivery_address": {
                            "type": "string",
                            "description": "The delivery address, such as '234 Lake Eola Park'."
                        },
                        "delivery_speed": {
                            "type": "string",
                            "description": "The delivery speed option.",
                            "enum": ["standard", "express"]
                        },
                        "need_cutlery": {
                            "type": "string",
                            "description": "Whether cutlery is needed.",
                            "enum": ["yes", "no"]
                        }
                    },
                    "required": ["food_category", "delivery_address", "delivery_speed", "need_cutlery"],
                },
            },
        }
    
    @staticmethod
    def get_output_example():
        return json.dumps({"order_status": "success"})