import json
from typing import Any, Dict
from .base_tool import BaseTool


class BookFlight(BaseTool):
    @staticmethod
    def call(
        data: Dict[str, Any],
        flight_id: str,  # FL001
        payment_method: str, # ["credit_card", "PayPal", "apple_pay"]
        insurance: str,  # ["yes", "no"]
    ) -> str:
        if payment_method not in ["credit_card", "PayPal", "apple_pay"]:
            return f"Error: Invalid payment_method: {payment_method}"
        
        if insurance not in ["yes", "no"]:
            return f"Error: Invalid insurance: {insurance}"
        
        book_info = {"book_status": "success"}
        return json.dumps(book_info)
        
    
    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "book_flight",
                "description": "Book a flight with specified flight ID, payment method and insurance option",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "flight_id": {
                            "type": "string",
                            "description": "The flight ID to book, such as 'FL1231'."
                        },
                        "payment_method": {
                            "type": "string",
                            "description": "The payment method for booking.",
                            "enum": ["credit_card", "PayPal", "apple_pay"]
                        },
                        "insurance": {
                            "type": "string",
                            "description": "Whether to purchase travel insurance.",
                            "enum": ["yes", "no"]
                        }
                    },
                    "required": ["flight_id", "payment_method", "insurance"],
                },
            },
        }
    
    @staticmethod
    def get_output_example():
        return json.dumps({"book_status": "success"})