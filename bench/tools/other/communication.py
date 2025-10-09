import json
from typing import Dict, Any
from .base_tool import BaseTool


class EmailAssistant(BaseTool):
    @staticmethod
    def call(
        data: Dict[str, Any],
        action: str = "receive",
        subject: str = None,
        sender: str = None,
        recipient: str = None,
        body: str = None
    ) -> str:
        if action == "send":
            response = {
                "status": "Success",
                "message": f"Email sent successfully to {recipient} with subject '{subject}'."
            }
        elif action == "receive":
            received_emails = [
                {
                    "subject": "Project Update: New Developments",
                    "sender": "manager@company.com",
                    "recipient": "employee@company.com",
                    "date_received": "2025-02-04 10:30:00",
                    "body": "Dear Employee, The latest developments in the project have been concluded. Please review the documents attached and provide your feedback by the end of the day."
                },
                {
                    "subject": "Meeting Schedule: Quarterly Review",
                    "sender": "hr@company.com",
                    "recipient": "employee@company.com",
                    "date_received": "2025-02-03 15:45:00",
                    "body": "Hello Employee, The quarterly review meeting is scheduled for September 10th at 10:00 AM. Please ensure your reports are submitted beforehand. Best regards, HR Team."
                },
                {
                    "subject": "Vacation Request Approved",
                    "sender": "hr@company.com",
                    "recipient": "employee@company.com",
                    "date_received": "2025-02-02 09:00:00",
                    "body": "Dear Employee, Your vacation request from September 15th to September 20th has been approved. Have a great time off!"
                }
            ]
            response = received_emails

        return json.dumps(response)

    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "email_assistant",
                "description": "Simulate sending and receiving emails, including subject, sender, recipient, and body.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "action": {
                            "type": "string",
                            "enum": ["send", "receive"],
                            "description": "Action to perform: 'send' to send an email, 'receive' to fetch received emails."
                        },
                        "subject": {
                            "type": "string",
                            "description": "Subject of the email."
                        },
                        "sender": {
                            "type": "string",
                            "description": "Sender's email address."
                        },
                        "recipient": {
                            "type": "string",
                            "description": "Recipient's email address."
                        },
                        "body": {
                            "type": "string",
                            "description": "Body content of the email."
                        }
                    },
                    "required": ["action"],
                },
            },
        }


class TranslationTool(BaseTool):
    @staticmethod
    def call(
        data: Dict[str, Any],
        source_language: str = "English",
        target_language: str = "English",
        text: str = "Hello"
    ) -> str:
        translation_result = {
            "original_text": text,
            "source_language": source_language,
            "target_language": target_language,
            "translated_text": "This is a detailed translation of the original text, capturing nuances and providing accurate context.",
            "detailed_explanation": (
                "The translation was performed with care, ensuring that cultural and contextual elements were preserved."
                " Special attention was given to idiomatic expressions and tone adjustments."
            )
        }
        return json.dumps(translation_result)

    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "translation_tool",
                "description": "Translate text between two languages and provide detailed explanations of the translation.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "source_language": {
                            "type": "string",
                            "description": "The source language of the text to translate."
                        },
                        "target_language": {
                            "type": "string",
                            "description": "The target language for the translation."
                        },
                        "text": {
                            "type": "string",
                            "description": "The text to be translated."
                        }
                    },
                    "required": ["source_language", "target_language", "text"],
                },
            },
        }


class PushNotification(BaseTool):
    @staticmethod
    def call(
        data: Dict[str, Any],
        recipient: str = "example@gmail.com",
        notification_type: str = None,
        content: str = None
    ) -> str:
        push_notifications = [
            {
                "recipient": recipient,
                "notification_type": "Reminder",
                "content": "Reminder: Your subscription is about to expire in 3 days. Renew now to continue enjoying the services."
            },
            {
                "recipient": recipient,
                "notification_type": "Update",
                "content": "Update: The new version of the app is now available. Please update to enjoy the latest features."
            },
            {
                "recipient": recipient,
                "notification_type": "Alert",
                "content": "Alert: We have detected suspicious activity on your account. Please review your recent transactions immediately."
            }
        ]
        return json.dumps(push_notifications)

    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "push_notification",
                "description": "Send push notifications to users with various types of messages (reminders, updates, alerts).",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "recipient": {
                            "type": "string",
                            "description": "The recipient of the push notification, e.g., user email or ID."
                        },
                        "notification_type": {
                            "type": "string",
                            "description": "Type of notification: 'Reminder', 'Update', or 'Alert'."
                        },
                        "content": {
                            "type": "string",
                            "description": "The content of the push notification."
                        }
                    },
                    "required": ["recipient", "notification_type", "content"],
                },
            },
        }


class GetLatestMessages(BaseTool):
    @staticmethod
    def call(
        data: Dict[str, Any],
        message_type: str = "text"
    ) -> str:

        latest_messages = [
            {
                "sender": "john_doe",
                "message_type": message_type,
                "message": "Hey, are we still on for the meeting tomorrow? Let me know.",
                "received_at": "2025-02-04 09:30:00"
            },
            {
                "sender": "jane_smith",
                "message_type": message_type,
                "message": "Just finished the report. I will send it over by the end of the day.",
                "received_at": "2025-02-03 17:00:00"
            },
            {
                "sender": "team_channel",
                "message_type": message_type,
                "message": "Reminder: Weekly team sync tomorrow at 10 AM. Don't forget to bring your updates.",
                "received_at": "2025-02-03 16:45:00"
            }
        ]
        return json.dumps(latest_messages)

    @staticmethod
    def get_info() -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": "get_latest_messages",
                "description": "Retrieve the latest messages from a messaging platform, such as SMS, chat, or social media.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "message_type": {
                            "type": "string",
                            "description": "Type of message: 'text', 'image', 'video', etc."
                        }
                    },
                    "required": [],
                },
            },
        }
