import json
from typing import Any, Dict
from .base_tool import BaseTool


class SearchMovie(BaseTool):
    @staticmethod
    def call(
        data: Dict[str, Any],
        date: str,  # 2025-02-01
        genre: str = None, # action
        cinema: str = None, # AMC Theatres
    ) -> str:
        movie_data = data["movie"]
        if date not in movie_data.keys():
            return f"Invalid date: {date}"
        
        movie_info  = []
        for movie_item in movie_data[date]:
            if genre is not None and movie_item["genre"] != genre:
                continue
            
            if cinema is not None and cinema != movie_item["cinema"]:
                continue
            
            movie_info.append({"movie_id": movie_item["movie_id"], "movie_title": movie_item["title"]})
        
        return json.dumps(movie_info)
        
    
    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "search_movie",
                "description": "Search for movies on a specific date, optionally filtered by movie genre and cinema",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "date": {
                            "type": "string",
                            "description": "The date to search for movies in YYYY-MM-DD format, such as '2025-02-01'."
                        },
                        "genre": {
                            "type": "string",
                            "description": "The movie genre, such as 'action'."
                        },
                        "cinema": {
                            "type": "string",
                            "description": "The cinema showing the movie, such as 'AMC Theatres'."
                        }
                    },
                    "required": ["date", "genre", "cinema"],
                },
            },
        }
    
    @staticmethod
    def get_output_example():
        music_example = [{"movie_id": "391", "movie_title": "Titanic"}]
        return json.dumps(music_example)