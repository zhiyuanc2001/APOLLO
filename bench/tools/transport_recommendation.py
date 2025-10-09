import json
from typing import Any, Dict
from .base_tool import BaseTool


class TransportRecommendation(BaseTool):
    @staticmethod
    def call(
        data: Dict[str, Any],
        recommendation: str,
    ) -> str:
        
        return json.dumps({"status": "success"})
        
    
    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "transport_recommendation",
                "description": "Provide the transport recommendation for the user.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "recommendation": {
                            "type": "string",
                            "description": "The recommendation result, such as 'walk'.",
                            "enum": ["walk", "bike", "ride", "bus"]
                        }
                    },
                    "required": ["recommendation"],
                },
            },
        }
    
    @staticmethod
    def get_output_example():

        return json.dumps({"status": "success"})