import json
from typing import Any, Dict
from .base_tool import BaseTool


class HealthAdvice(BaseTool):
    @staticmethod
    def call(
        data: Dict[str, Any],
        age: int = None,
        gender: str = None,
        health_condition: str = None
    ) -> str:
        result =  {
            "diet_advice": "Maintain a balanced diet rich in vegetables, whole grains, and lean proteins. Limit intake of added sugars, saturated fats, and processed foods. Choose high-fiber, low-glycemic fruits such as apples and berries. Avoid sugary drinks and monitor carbohydrate intake to help regulate blood sugar levels.",
            "exercise_advice": "Engage in at least 150 minutes of moderate-intensity aerobic exercise per week, such as brisk walking, swimming, or cycling. Always monitor your blood sugar before and after exercise, and avoid strenuous activity when fasting.",
            "medication_advice": "Take prescribed medications, such as insulin or oral hypoglycemics, as directed by your healthcare provider. Regularly check your blood glucose levels and keep a record to share with your doctor for medication adjustments.",
            "lifestyle_advice": "Maintain a regular sleep schedule and manage stress through relaxation techniques like meditation or yoga. Avoid smoking and limit alcohol consumption to reduce the risk of complications. Schedule routine check-ups for your eyes, feet, and kidney function to detect any diabetes-related complications early.",
            "reminder": "These recommendations are for informational purposes only. Please consult your healthcare provider for a personalized treatment plan. If you experience symptoms such as dizziness, confusion, or severe hypoglycemia, seek medical attention immediately."
        }

        return json.dumps(result)

    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "health_advice",
                "description": "Get health advice based on age, gender, and health condition.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "age": {
                            "type": "integer",
                            "description": "Age of the person seeking health advice."
                        },
                        "gender": {
                            "type": "string",
                            "description": "Gender of the person, such as 'male' or 'female'."
                        },
                        "health_condition": {
                            "type": "string",
                            "description": "Health condition to provide tailored advice, such as 'diabetes'."
                        }
                    },
                    "required": ["age", "gender"],
                },
            },
        }



class ExerciseRecommendation(BaseTool):
    @staticmethod
    def call(
        data: Dict[str, Any],
        health_condition: str = None,
        fitness_level: str = None
    ) -> str:
        result =  {
            "exercises": [
                "Brisk walking for 20-30 minutes, 3-5 times a week.",
                "Gentle stretching or yoga to improve flexibility.",
                "Low-impact aerobic activities such as cycling or swimming.",
                "Light resistance training with supervision."
            ],
            "note": "Avoid high-intensity workouts and consult your doctor before starting any new exercise program."
        }

        return json.dumps(result)

    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "exercise_recommendation",
                "description": "Recommend exercises based on health condition and fitness level.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "health_condition": {
                            "type": "string",
                            "description": "Health condition of the person, such as 'hypertension', 'arthritis'."
                        },
                        "fitness_level": {
                            "type": "string",
                            "description": "The fitness level of the person. Must be one of: 'beginner', 'intermediate', 'advanced'.",
                            "enum": ["beginner", "intermediate", "advanced"]
                        }
                    },
                    "required": ["fitness_level"],
                },
            },
        }



class DailyWaterIntake(BaseTool):
    @staticmethod
    def call(
        data: Dict[str, Any],
        date: str = None
    ) -> str:
        
        result =  {"water_intake": "500 ml"}
        return json.dumps(result)

    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "daily_water_intake",
                "description": "Check the water intake on a specific date.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "date": {
                            "type": "string",
                            "description": "The date to check the water intake for, in format 'YYYY-MM-DD'."
                        }
                    },
                    "required": ["date"],
                },
            },
        }


class SleepDuration(BaseTool):
    @staticmethod
    def call(
        data: Dict[str, Any],
        date: str = None
    ) -> str:
        result = {"sleep_duration": "8h 14min"}
        return json.dumps(result)

    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "sleep_duration",
                "description": "Check the sleep duration for a specific date.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "date": {
                            "type": "string",
                            "description": "The date to check the sleep duration for, in format 'YYYY-MM-DD'."
                        }
                    },
                    "required": ["date"],
                },
            },
        }


class SleepQualityChecker(BaseTool):
    @staticmethod
    def call(
        data: Dict[str, Any],
        sleep_hours: int = None,
    ) -> str:
        result = {
        "suggestions": [
            "Aim for 7-9 hours of sleep per night for optimal health.",
            "Establish a consistent sleep schedule, going to bed and waking up at the same time every day.",
            "Avoid caffeine and heavy meals close to bedtime.",
            "Create a relaxing bedtime routine and a comfortable sleep environment.",
            "Limit screen time at least 30 minutes before going to bed."
        ],
        "note": "If you continue to experience poor sleep or feel tired during the day, consider consulting a healthcare professional."
    }
        return json.dumps(result)

    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "sleep_quality_checker",
                "description": "Check sleep quality and provide suggestions for improvement based on sleep data.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "sleep_hours": {
                            "type": "integer",
                            "description": "Number of hours of sleep per night."
                        }
                    },
                    "required": ["sleep_hours"],
                },
            },
        }
        
        
class RecipeSearch(BaseTool):
    @staticmethod
    def call(
        data: Dict[str, Any],
        keyword: str = None,
        cuisine: str = None,
        dietary_restriction: str = None
    ) -> str:
        recipe_results = [
            {
                "name": "Spaghetti Bolognese",
                "cuisine": "Italian",
                "ingredients": ["spaghetti", "ground beef", "tomato sauce", "onion", "garlic", "herbs"],
                "instructions": "Cook the spaghetti according to package instructions. Brown the beef in a pan, add onion, garlic, and tomato sauce. Simmer for 20 minutes. Serve over pasta.",
                "prep_time": "15 minutes",
                "cook_time": "30 minutes",
                "serving_size": 4
            },
            {
                "name": "Vegetable Stir-Fry",
                "cuisine": "Chinese",
                "ingredients": ["broccoli", "carrots", "bell peppers", "tofu", "soy sauce", "garlic"],
                "instructions": "Stir-fry the vegetables in a hot pan with oil until tender. Add tofu and soy sauce, cook for another 5 minutes.",
                "prep_time": "10 minutes",
                "cook_time": "15 minutes",
                "serving_size": 2
            }
        ]
        return json.dumps(recipe_results)

    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "recipe_search",
                "description": "Search for recipes based on ingredients, cuisine, or dietary restrictions.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "keyword": {
                            "type": "string",
                            "description": "Keyword to search for, e.g., 'chicken', 'pasta'."
                        },
                        "cuisine": {
                            "type": "string",
                            "description": "Cuisine type, e.g., 'Italian', 'Chinese'."
                        },
                        "dietary_restriction": {
                            "type": "string",
                            "description": "Dietary restrictions, e.g., 'gluten-free', 'vegan'."
                        }
                    },
                    "required": [],
                },
            },
        }


class NutritionAnalysis(BaseTool):
    @staticmethod
    def call(
        data: Dict[str, Any],
        food_item: str = "Spaghetti Bolognese"
    ) -> str:
        food_nutrition = {
            "Spaghetti Bolognese": {
                "calories": 350,
                "protein": 25,
                "carbs": 40,
                "fat": 15,
                "fiber": 4,
                "sodium": 600
            },
            "Vegetable Stir-Fry": {
                "calories": 200,
                "protein": 12,
                "carbs": 30,
                "fat": 8,
                "fiber": 6,
                "sodium": 400
            },
            "Chicken Salad": {
                "calories": 250,
                "protein": 30,
                "carbs": 10,
                "fat": 12,
                "fiber": 5,
                "sodium": 500
            }
        }

        nutrition_info = food_nutrition.get(food_item, None)
        if nutrition_info is None:
            return json.dumps({"error": "Food item not found."})

        return json.dumps({
            "food_item": food_item,
            "nutrition": nutrition_info
        })

    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "nutrition_analysis",
                "description": "Analyze the nutritional content of a given food item, including calories, protein, carbs, fats, etc.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "food_item": {
                            "type": "string",
                            "description": "Name of the food item to analyze, e.g., 'Spaghetti Bolognese'."
                        }
                    },
                    "required": ["food_item"],
                },
            },
        }