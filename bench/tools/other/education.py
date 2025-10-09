import json
from typing import Dict, Any
from .base_tool import BaseTool


class CourseSearch(BaseTool):
    @staticmethod
    def call(
        data: Dict[str, Any],
        subject: str = None,
        level: str = None
    ) -> str:
        course_list = [
            {
                "course_name": "Introduction to Machine Learning",
                "subject": "Computer Science",
                "level": "Intermediate",
                "duration_weeks": 8,
                "description": "Learn the basics of machine learning including supervised and unsupervised algorithms.",
                "instructor": "Dr. Emily Carter"
            },
            {
                "course_name": "Basic Algebra",
                "subject": "Mathematics",
                "level": "Beginner",
                "duration_weeks": 6,
                "description": "Understand the fundamentals of algebra including equations and graphing.",
                "instructor": "Prof. John Smith"
            }
        ]
        return json.dumps(course_list)

    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "course_search",
                "description": "Search for available courses by subject or level.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "subject": {
                            "type": "string",
                            "description": "The subject area to search for, e.g., 'Mathematics', 'Computer Science'."
                        },
                        "level": {
                            "type": "string",
                            "description": "The course level, e.g., 'Beginner', 'Intermediate', 'Advanced'."
                        }
                    },
                    "required": [],
                },
            },
        }


class HomeworkChecker(BaseTool):
    @staticmethod
    def call(
        data: Dict[str, Any],
        homework_text: str = None
    ) -> str:
        feedback = {
            "score": 85,
            "comments": [
                "The introduction is clear and well-written.",
                "Consider adding more evidence to support your main argument.",
                "Grammar and punctuation are mostly correct, but there are a few minor errors."
            ],
            "suggestions": "Focus on providing concrete examples in the body paragraphs and avoid vague statements."
        }
        return json.dumps(feedback)

    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "homework_checker",
                "description": "Evaluate and provide feedback on a piece of homework text.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "homework_text": {
                            "type": "string",
                            "description": "The content of the homework to be checked."
                        }
                    },
                    "required": ["homework_text"],
                },
            },
        }


class ExamPractice(BaseTool):
    @staticmethod
    def call(
        data: Dict[str, Any],
        subject: str = None,
        difficulty: str = "Medium"
    ) -> str:
        questions = [
            {
                "question": "What is the derivative of x^2 + 3x + 2?",
                "options": ["2x + 3", "x + 3", "2x", "3x + 2"],
                "answer": "2x + 3",
                "explanation": "The derivative of x^2 is 2x, and the derivative of 3x is 3."
            },
            {
                "question": "Which sorting algorithm has the best average time complexity?",
                "options": ["Bubble Sort", "Merge Sort", "Insertion Sort", "Selection Sort"],
                "answer": "Merge Sort",
                "explanation": "Merge Sort has O(n log n) complexity on average."
            }
        ]
        return json.dumps({
            "subject": subject,
            "difficulty": difficulty,
            "questions": questions
        })

    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "exam_practice",
                "description": "Generate practice exam questions based on subject and difficulty level.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "subject": {
                            "type": "string",
                            "description": "The subject for the practice exam, e.g., 'Mathematics', 'Physics'."
                        },
                        "difficulty": {
                            "type": "string",
                            "description": "The difficulty level, e.g., 'Easy', 'Medium', 'Hard'."
                        }
                    },
                    "required": ["subject"],
                },
            },
        }


class VocabularyTrainer(BaseTool):
    @staticmethod
    def call(
        data: Dict[str, Any],
        language: str = "English",
        level: str = "Intermediate"
    ) -> str:
        vocabulary_list = [
            {
                "word": "ubiquitous",
                "definition": "Present, appearing, or found everywhere.",
                "example_sentence": "Smartphones have become ubiquitous in modern society."
            },
            {
                "word": "meticulous",
                "definition": "Showing great attention to detail; very careful and precise.",
                "example_sentence": "She is meticulous in her research notes."
            },
            {
                "word": "benevolent",
                "definition": "Well meaning and kindly.",
                "example_sentence": "He was a benevolent leader who always cared for his people."
            }
        ]
        return json.dumps({
            "language": language,
            "level": level,
            "words": vocabulary_list
        })

    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "vocabulary_trainer",
                "description": "Generate vocabulary lists with definitions and example sentences for language learning.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "language": {
                            "type": "string",
                            "description": "The target language, e.g., 'English', 'Spanish'."
                        },
                        "level": {
                            "type": "string",
                            "description": "Proficiency level, e.g., 'Beginner', 'Intermediate', 'Advanced'."
                        }
                    },
                    "required": ["language"],
                },
            },
        }
