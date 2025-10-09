import json
from typing import Any, Dict
from .base_tool import BaseTool


class BookMovieTicket(BaseTool):
    @staticmethod
    def call(
        data: Dict[str, Any],
        movie_id: str,  # 329
        hall_type: str,  # ["standard", "IMAX"]
        payment_method: str, # ["credit_card", "PayPal", "apple_pay"]
    ) -> str:
        if payment_method not in ["credit_card", "PayPal", "apple_pay"]:
            return f"Error: Invalid payment_method: {payment_method}"
        
        if hall_type not in ["standard", "IMAX"]:
            return f"Error: Invalid hall_type: {hall_type}"
        
        book_info = {"book_status": "success"}
        return json.dumps(book_info)
        
    
    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "book_movie_ticket",
                "description": "Book a movie ticket with specified movie ID, hall type and payment method",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "movie_id": {
                            "type": "string",
                            "description": "The movie ID to book, such as '329'."
                        },
                        "hall_type": {
                            "type": "string",
                            "description": "The type of movie hall.",
                            "enum": ["standard", "IMAX"]
                        },
                        "payment_method": {
                            "type": "string",
                            "description": "The payment method for booking.",
                            "enum": ["credit_card", "PayPal", "apple_pay"]
                        }
                    },
                    "required": ["movie_id", "hall_type", "payment_method"],
                },
            },
        }
    
    @staticmethod
    def get_output_example():
        return json.dumps({"book_status": "success"})