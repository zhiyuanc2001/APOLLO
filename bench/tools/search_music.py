import json
from typing import Any, Dict
from .base_tool import BaseTool


class SearchMusic(BaseTool):
    @staticmethod
    def call(
        data: Dict[str, Any],
        genre: str = None,  # pop
        artist: str = None, # Taylor Swift
    ) -> str:
        music_data = data["music"]
        music_info = []
        for music in music_data:
            if genre is not None and music.get("genre") != genre:
                continue
            
            if artist is not None and music.get("artist") != artist:
                continue
            
            music_info.append(music.get("music_name"))
        music_info = music_info[:3]

        return json.dumps(music_info)
        
    
    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "search_music",
                "description": "Search for music based on genre and/or artist criteria",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "genre": {
                            "type": "string",
                            "description": "The music genre to search for, such as 'rock'.",
                            "enum": ["pop", "rock", "rap"]
                        },
                        "artist": {
                            "type": "string",
                            "description": "The artist name to search for, such as 'Taylor Swift'."
                        }
                    },
                    "required": ["genre", "artist"],
                },
            },
        }
        
    @staticmethod
    def get_output_example():
        music_example = ["Perfect", "Love Story"]
        return json.dumps(music_example)