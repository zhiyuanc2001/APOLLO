import json
from typing import Dict, Any
from .base_tool import BaseTool


class SearchProducts(BaseTool):
    @staticmethod
    def call(
        data: Dict[str, Any],
        keyword: str = None,
        category: str = None,
        min_price: float = None,
        max_price: float = None,
    ) -> str:

        product_results = [
            {
                "name": "Wireless Bluetooth Headphones",
                "price": 59.99,
                "category": "electronics",
                "availability": "in stock"
            },
            {
                "name": "Noise Cancelling Headphones",
                "price": 129.99,
                "category": "electronics",
                "availability": "limited stock"
            }
        ]
        return json.dumps(product_results)

    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "search_products",
                "description": "Search for products by keyword, category, or price range.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "keyword": {
                            "type": "string",
                            "description": "Keyword to search for, e.g., 'headphones'."
                        },
                        "category": {
                            "type": "string",
                            "description": "The category of products to search for.",
                            "enum": ["electronics", "clothing", "home", "beauty", "sports", "books"]
                        },
                        "min_price": {
                            "type": "number",
                            "description": "The minimum price for the search filter."
                        },
                        "max_price": {
                            "type": "number",
                            "description": "The maximum price for the search filter."
                        }
                    },
                    "required": ["category"],
                },
            },
        }


class GetTrendingProducts(BaseTool):
    @staticmethod
    def call(
        data: Dict[str, Any],
        category: str = None
    ) -> str:
        trending_products = [
            {
                "name": "Smart Fitness Watch",
                "price": 199.99,
                "category": "electronics",
                "popularity_score": 9.8
            },
            {
                "name": "Eco-Friendly Water Bottle",
                "price": 15.99,
                "category": "sports",
                "popularity_score": 9.2
            }
        ]
        return json.dumps(trending_products)

    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "get_trending_products",
                "description": "Get the current trending or popular products for a given category.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "category": {
                            "type": "string",
                            "description": "The category of products to get trending items for.",
                            "enum": ["electronics", "clothing", "home", "beauty", "sports", "books"]
                        }
                    },
                    "required": ["category"],
                },
            },
        }




class CheckProductAvailability(BaseTool):
    @staticmethod
    def call(
        data: Dict[str, Any],
        product_name: str = "iPhone 15",
        location: str = None
    ) -> str:
        availability_info = {
            "product_name": product_name,
            "stores": [
                {
                    "store_name": "Downtown Store",
                    "availability": "in stock",
                    "stock_quantity": 12
                },
                {
                    "store_name": "Mall Store",
                    "availability": "out of stock",
                    "stock_quantity": 0
                }
            ]
        }
        return json.dumps(availability_info)

    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "check_product_availability",
                "description": "Check the availability of a product across different stores.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "product_name": {
                            "type": "string",
                            "description": "The name of the product to check, e.g., 'iPhone 15 Pro'."
                        },
                        "location": {
                            "type": "string",
                            "description": "Optional location to filter stores, such as 'New York'."
                        }
                    },
                    "required": ["product_name"],
                },
            },
        }



class GetProductDetails(BaseTool):
    @staticmethod
    def call(
        data: Dict[str, Any],
        product_name: str = "iPhone 15 Pro"
    ) -> str:
        product_details = {
            "name": product_name,
            "price": 999.99,
            "category": "electronics",
            "description": "A high-end smartphone with advanced camera features and 5G connectivity.",
            "availability": "in stock"
        }
        return json.dumps(product_details)

    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "get_product_details",
                "description": "Retrieve detailed information about a specific product.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "product_name": {
                            "type": "string",
                            "description": "The name of the product, e.g., 'MacBook Air M3'."
                        }
                    },
                    "required": ["product_name"],
                },
            },
        }


class SubwayRouteSearch(BaseTool):
    @staticmethod
    def call(
        data: Dict[str, Any],
        start_station: str = None,
        end_station: str = None,
        preferred_route: str = None
    ) -> str:

        route_info = {
            "start_station": start_station,
            "end_station": end_station,
            "estimated_time": "35 minutes",
            "total_stops": 12,
            "fare": 4.5,
            "routes": [
                {
                    "steps": [
                        {
                            "line": "Line 2",
                            "from": start_station,
                            "to": "Central Station",
                            "num_stops": 5,
                            "instruction": f"Take Line 2 from {start_station} to Central Station."
                        },
                        {
                            "line": "Line 5",
                            "from": "Central Station",
                            "to": end_station,
                            "num_stops": 7,
                            "instruction": f"Transfer to Line 5 at Central Station and travel to {end_station}."
                        }
                    ],
                    "total_transfers": 1
                }
            ],
            "notice": "Service may be delayed during rush hour."
        }
        return json.dumps(route_info)

    @staticmethod
    def get_info() -> Dict[str, Any]:

        return {
            "type": "function",
            "function": {
                "name": "subway_route_search",
                "description": "Find subway routes between two stations, including estimated travel time, fare, and transfer details.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "start_station": {
                            "type": "string",
                            "description": "The starting subway station name, e.g., 'Times Square'."
                        },
                        "end_station": {
                            "type": "string",
                            "description": "The destination subway station name, e.g., 'Brooklyn Bridge'."
                        },
                        "preferred_route": {
                            "type": "string",
                            "description": "Optional. Preferred route type, e.g., 'fastest', 'least transfers', or 'cheapest'."
                        }
                    },
                    "required": ["start_station", "end_station"],
                },
            },
        }
