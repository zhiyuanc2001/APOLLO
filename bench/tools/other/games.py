import json
from typing import Dict, Any
from .base_tool import BaseTool


class GameRecommendation(BaseTool):
    @staticmethod
    def call(
        data: Dict[str, Any],
        genre: str = None,
        platform: str = None,
        min_rating: float = 4.0
    ) -> str:

        recommended_games = [
            {
                "game_name": "The Witcher 3: Wild Hunt",
                "genre": "Action RPG",
                "platform": "PC, PS4, Xbox One",
                "rating": 4.9,
                "description": "An epic open-world RPG with rich storylines and immersive gameplay.",
                "release_year": 2015
            },
            {
                "game_name": "Stardew Valley",
                "genre": "Simulation",
                "platform": "PC, Switch, PS4",
                "rating": 4.8,
                "description": "A farming simulation game where you can grow crops, raise animals, and build relationships.",
                "release_year": 2016
            },
            {
                "game_name": "Overwatch",
                "genre": "First-Person Shooter",
                "platform": "PC, PS4, Xbox One",
                "rating": 4.6,
                "description": "A fast-paced team-based shooter with unique heroes and abilities.",
                "release_year": 2016
            }
        ]
        
        # Filter by rating if provided
        if min_rating:
            recommended_games = [game for game in recommended_games if game["rating"] >= min_rating]
        
        return json.dumps(recommended_games)

    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "game_recommendation",
                "description": "Recommend games based on genre, platform, and minimum rating.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "genre": {
                            "type": "string",
                            "description": "Preferred game genre, e.g., 'Action', 'RPG', 'Simulation'."
                        },
                        "platform": {
                            "type": "string",
                            "description": "Preferred gaming platform, e.g., 'PC', 'PS4', 'Xbox'."
                        },
                        "min_rating": {
                            "type": "number",
                            "description": "Minimum rating to filter recommended games, e.g., 4.0."
                        }
                    },
                    "required": ["genre"],
                },
            },
        }



class PlayerStatsQuery(BaseTool):
    @staticmethod
    def call(
        data: Dict[str, Any],
        game_name: str = "Overwatch",
        player_id: str = "1003"
    ) -> str:

        player_stats = {
            "player_id": player_id,
            "game_name": game_name,
            "rank": "Platinum",
            "win_rate": 0.75,
            "total_kills": 1200,
            "matches_played": 200,
            "last_match_result": "Win",
            "last_match_kills": 25,
            "last_match_deaths": 5
        }
        
        return json.dumps(player_stats)

    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "player_stats_query",
                "description": "Query a player's performance stats in a specific game.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "game_name": {
                            "type": "string",
                            "description": "The game in which the player’s stats will be checked, e.g., 'Overwatch', 'Fortnite'."
                        },
                        "player_id": {
                            "type": "string",
                            "description": "The player's unique ID or username."
                        }
                    },
                    "required": ["game_name", "player_id"],
                },
            },
        }


class MultiplayerMatchmaking(BaseTool):
    @staticmethod
    def call(
        data: Dict[str, Any],
        game_name: str = "Overwatch",
        skill_level: str = "Bronze",
        available_time: str = "1 hour"
    ) -> str:

        match_info = {
            "game_name": game_name,
            "skill_level": skill_level,
            "available_time": available_time,
            "matched_team": [
                {"player_name": "Player1", "skill_level": "Gold", "role": "Tank"},
                {"player_name": "Player2", "skill_level": "Platinum", "role": "DPS"},
                {"player_name": "Player3", "skill_level": "Gold", "role": "Support"},
                {"player_name": "Player4", "skill_level": "Gold", "role": "Tank"}
            ],
            "estimated_wait_time": "5 minutes",
            "match_start_time": "2025-09-04 20:00"
        }
        
        return json.dumps(match_info)

    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "multiplayer_matchmaking",
                "description": "Match players in a multiplayer game based on their skill level and available time.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "game_name": {
                            "type": "string",
                            "description": "The game to match players in, e.g., 'Overwatch', 'Apex Legends'."
                        },
                        "skill_level": {
                            "type": "string",
                            "description": "The skill level of the player, e.g., 'Bronze', 'Silver', 'Gold', 'Platinum'."
                        },
                        "available_time": {
                            "type": "string",
                            "description": "The available time for playing the game, e.g., '15 minutes', '1 hour'."
                        }
                    },
                    "required": ["game_name", "skill_level", "available_time"],
                },
            },
        }
