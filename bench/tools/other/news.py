import json
from typing import Any, Dict
from .base_tool import BaseTool


class SearchNews(BaseTool):
    @staticmethod
    def call(
        data: Dict[str, Any],
        keyword: str = None,
        category: str = None,
        date: str = None,
    ) -> str:
        news_results = [
            {
                "title": "Global Markets Rally Amid Economic Recovery",
                "source": "Reuters",
                "date": "2025-09-04",
                "url": "https://news.example.com/global-markets-rally"
            },
            {
                "title": "Tech Giants Release New AI Tools",
                "source": "BBC",
                "date": "2025-09-03",
                "url": "https://news.example.com/tech-giants-ai"
            }
        ]
        return json.dumps(news_results)

    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "search_news",
                "description": "Search for news articles by keyword, category, or date.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "keyword": {
                            "type": "string",
                            "description": "Keyword to search for in news articles, such as 'economy'."
                        },
                        "category": {
                            "type": "string",
                            "description": "The category of news to search for.",
                            "enum": ["politics", "sports", "technology", "business", "health", "entertainment"]
                        },
                        "date": {
                            "type": "string",
                            "description": "The date of the news in format YYYY-MM-DD."
                        }
                    },
                    "required": ["keyword", "category", "date"],
                },
            },
        }
    
    

class GetTopHeadlines(BaseTool):
    @staticmethod
    def call(
        data: Dict[str, Any],
        category: str = None,
        country: str = None
    ) -> str:
        top_headlines = [
            {
                "title": "Hurricane Approaches Florida Coast",
                "source": "CNN",
                "date": "2025-09-04",
                "url": "https://news.example.com/hurricane-florida"
            },
            {
                "title": "Stock Market Hits Record High",
                "source": "Bloomberg",
                "date": "2025-09-04",
                "url": "https://news.example.com/stock-market-record"
            }
        ]
        return json.dumps(top_headlines)

    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "get_top_headlines",
                "description": "Get the latest top headlines for a given news category or country.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "category": {
                            "type": "string",
                            "description": "The category of news for top headlines.",
                            "enum": ["politics", "sports", "technology", "business", "health", "entertainment"]
                        },
                        "country": {
                            "type": "string",
                            "description": "Country code for regional headlines, e.g., 'us' for the United States or 'uk' for the United Kingdom."
                        }
                    },
                    "required": ["category"],
                },
            },
        }

class GetNewsSummary(BaseTool):
    @staticmethod
    def call(
        data: Dict[str, Any],
        topic: str = "artificial intelligence"
    ) -> str:
        summary_result = {
            "topic": topic,
            "summary": (
                "AI technology is advancing rapidly, with new tools emerging across healthcare, "
                "finance, and education. Major companies are investing heavily in innovation."
            ),
            "last_updated": "2025-09-04"
        }
        return json.dumps(summary_result)

    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "get_news_summary",
                "description": "Get a summarized overview of news related to a specific topic.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "topic": {
                            "type": "string",
                            "description": "The topic to summarize news for, such as 'artificial intelligence' or 'climate change'."
                        }
                    },
                    "required": ["topic"],
                },
            },
        }
