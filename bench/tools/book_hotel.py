import json
from typing import Any, Dict
from .base_tool import BaseTool


class BookHotel(BaseTool):
    @staticmethod
    def call(
        data: Dict[str, Any],
        hotel_id: str,  # HT001
        payment_method: str, # ["credit_card", "PayPal", "apple_pay"]
    ) -> str:
        if payment_method not in ["credit_card", "PayPal", "apple_pay"]:
            return f"Error: Invalid payment_method: {payment_method}"
        
        book_info = {"book_status": "success"}
        return json.dumps(book_info)
        
    
    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "book_hotel",
                "description": "Book a hotel with specified hotel ID and payment method",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "hotel_id": {
                            "type": "string",
                            "description": "The hotel ID to book, such as 'HT001'."
                        },
                        "payment_method": {
                            "type": "string",
                            "description": "The payment method for booking.",
                            "enum": ["credit_card", "PayPal", "apple_pay"]
                        }
                    },
                    "required": ["hotel_id", "payment_method"],
                },
            },
        }
    
    @staticmethod
    def get_output_example():
        return json.dumps({"book_status": "success"})