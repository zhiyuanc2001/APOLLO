import logging
import os
import json
from typing import Any, Dict, Tuple, Optional
import re
from uuid import uuid4

import datasets
from verl.utils.rollout_trace import rollout_trace_op
from verl.utils.dataset import RLHFDataset
from verl.tools.base_tool import BaseTool
from verl.tools.schemas import OpenAIFunctionToolSchema

logger = logging.getLogger(__name__)
logger.setLevel(os.getenv("VERL_LOGGING_LEVEL", "WARN"))

# ********* RL on one length and generalize to other length **********


###################
##### Dataset #####
###################

class CustomRLHFDataset(RLHFDataset):

    def _read_files_and_tokenize(self):
        dataframes = []
        for parquet_file in self.data_files:
            # read parquet files and cache
            dataframe = datasets.load_dataset("parquet", data_files=parquet_file)["train"]
            dataframes.append(dataframe)
        self.dataframe: datasets.Dataset = datasets.concatenate_datasets(dataframes)

        print(f"dataset len: {len(self.dataframe)}")

        self.dataframe = self.maybe_filter_out_long_prompts(self.dataframe)



###################
##### Rewards #####
###################

# <tool_call>
# {"name": "get_distance", "arguments": "{\"city\": \"San Diego\", \"location_1\": \"1555 Mission Bay Rd\", \"location_2\": \"88 La Jolla Cove\"}"}
# </tool_call>

def extract_and_parse_tool_calls(text):
    pattern = r'<tool_call>(.*?)</tool_call>'
    matches = re.findall(pattern, text, re.DOTALL)
    
    parsed_calls = []
    for match in matches:
        try:
            clean_match = match.strip()
            # parse to json
            parsed_json = json.loads(clean_match)
            parsed_calls.append(parsed_json)
        except json.JSONDecodeError as e:
            logger.exception(f"Parser tool call error: {e}")
    return parsed_calls


def normalize_tool_call(tool):
    # transform tool format
    return (tool.get("name", ""), tuple(sorted(tool.get("arguments", {}).items())))

def compute_score(data_source, solution_str, ground_truth, extra_info=None):
    # load groundtruth from str
    ground_truth_parsed = json.loads(ground_truth)

    # extract tools in solution_str
    solution_tools: list[dict] = extract_and_parse_tool_calls(solution_str)

    ## for Qwen3 it output str in tool["arguments"] parse it
    for st in solution_tools:
        if "arguments" in st and isinstance(st["arguments"], str):
            try:
                st["arguments"] = json.loads(st["arguments"])
            except:
                st["arguments"] = {}
    
    # normalize
    ground_normalized = [normalize_tool_call(tool) for tool in ground_truth_parsed]
    solution_normalized = [normalize_tool_call(tool) for tool in solution_tools]

    # calculate accuracy
    if len(ground_normalized) == len(solution_normalized) and set(ground_normalized) == set(solution_normalized):
        accuracy = 1.0
    else:
        accuracy = 0.0
    
    # print(f"===================\nGround Parserd:\n{type(ground_truth_parsed)} || {ground_truth_parsed}\nSolution tools:\n{type(solution_tools)} || {solution_tools}\nAcc: {accuracy}\n===================")

    return accuracy



###################
###### Tools ######
###################

## read database
database_dir = "your dir/bench/database"

def load_json_data(file_path):
    with open(os.path.join(database_dir, file_path), 'r', encoding='utf-8') as rf:
        data = json.load(rf)
    return data

def load_database() -> dict[str, Any]:
    ## commute
    weather_weekends = load_json_data('weather_weekends.json')
    weather_workdays = load_json_data('weather_workdays.json')
    weather = {}
    cities = list(weather_weekends.keys())
    for city in cities:
        weather[city] = {**weather_weekends[city], **weather_workdays[city]}
    distance = load_json_data('distance.json')
    bus = load_json_data('bus.json')
    
    ## travel
    hotel = load_json_data('hotel.json')
    flight = load_json_data('flight.json')
    
    ## entertainment
    music = load_json_data('music.json')
    movie = load_json_data('movie.json')
    
    ## food
    beverage = load_json_data('beverage.json')
    
    ## user_info
    user_info = load_json_data('user_info.json')

    return {
        "user_info": user_info,
        "weather": weather, "distance": distance, "bus": bus,
        "hotel": hotel, "flight": flight,
        "music": music, "movie": movie,
        "beverage": beverage
    }

DATABASE = load_database()

## Tools for veRL
class CustomTool(BaseTool):
    def __init__(self, config: dict, tool_schema: OpenAIFunctionToolSchema):
        super().__init__(config, tool_schema)
        self._instance_dict = {}

    def get_openai_tool_schema(self) -> OpenAIFunctionToolSchema:
        return self.tool_schema

    async def create(self, instance_id: Optional[str] = None, ground_truth: Optional[str] = None, **kwargs) -> str:
        if instance_id is None:
            instance_id = str(uuid4())
        self._instance_dict[instance_id] = {
            "response": "",
            "ground_truth": ground_truth,
            "reward": [],
        }
        return instance_id

    async def calc_reward(self, instance_id: str, **kwargs) -> str:
        return self._instance_dict[instance_id]["reward"]

    async def release(self, instance_id: str, **kwargs) -> None:
        del self._instance_dict[instance_id]


class GetBusEta(CustomTool):
    def __init__(self, config: dict, tool_schema: OpenAIFunctionToolSchema):
        super().__init__(config, tool_schema)

    @rollout_trace_op
    async def execute(self, instance_id: str, parameters: dict[str, Any], **kwargs) -> Tuple[str, float, dict]:
        bus_data = DATABASE["bus"]
        city = parameters.get("city", "")
        route_number = parameters.get('route_number', '')
        location = parameters.get('location', '')
        current_time = parameters.get('current_time', '')

        if city not in bus_data.keys():
            return f"Error: Invalid city {city}", None, None
        city_bus_data = bus_data[city]

        if location not in city_bus_data:
            return f"Error: Invalid location {location}", None, None
        location_data = city_bus_data[location]

        bus_info = None
        for destination, info in location_data.items():
            if info["bus"] == route_number:
                bus_info = info
                break
        
        if bus_info is None:
            return f"Error: Invalid route_number {route_number}", None, None
        interval_str = bus_info["interval"]
        interval_minutes = int(interval_str.split()[0])
        
        current_hour, current_minute = map(int, current_time.split(':'))

        # calculate next bus time
        current_hour_start = current_hour * 60
        next_time_minutes = None
        time_in_hour = current_minute

        # find next bus
        next_bus_minute = ((time_in_hour // interval_minutes) + 1) * interval_minutes
        
        if next_bus_minute < 60:
            # current hour
            next_time_minutes = current_hour_start + next_bus_minute
        else:
            # next hour
            next_time_minutes = (current_hour + 1) * 60
        
        next_hour = next_time_minutes // 60
        next_minute = next_time_minutes % 60
        next_time = f"{next_hour:02d}:{next_minute:02d}"
        schedule_info = {
            "next_bus_eta": next_time
        }

        return json.dumps(schedule_info), None, None


class GetDistance(CustomTool):
    def __init__(self, config: dict, tool_schema: OpenAIFunctionToolSchema):
        super().__init__(config, tool_schema)

    @rollout_trace_op
    async def execute(self, instance_id: str, parameters: dict[str, Any], **kwargs) -> Tuple[str, float, dict]:
        city = parameters.get("city", "")
        location_1 = parameters.get("location_1", "")
        location_2 = parameters.get("location_2", "")

        distance_data = DATABASE["distance"]

        if city not in distance_data.keys():
            return f"Error: Invalid city {city}", None, None
        
        city_distance_data = distance_data[city]
        if location_1 not in city_distance_data.keys():
            return f"Error: Invalid location: {location_1}", None, None

        if location_2 not in city_distance_data[location_1].keys():
            return f"Error: Invalid location: {location_2}", None, None
        
        distance = city_distance_data[location_1][location_2]
        distance_info = {
            "distance": distance
        }

        return json.dumps(distance_info), None, None


class GetWeather(CustomTool):
    def __init__(self, config: dict, tool_schema: OpenAIFunctionToolSchema):
        super().__init__(config, tool_schema)

    @rollout_trace_op
    async def execute(self, instance_id: str, parameters: dict[str, Any], **kwargs) -> Tuple[str, float, dict]:
        weather_data = DATABASE["weather"]
        city = parameters.get("city", "")
        date = parameters.get("date", "")

        if city not in weather_data.keys():
            return f"Error: Invalid city: {city}", None, None
        
        city_weather_data = weather_data[city]

        if date not in city_weather_data.keys():
            return f"Error: Invalid date: {date}", None, None
        
        weather = city_weather_data[date]
        weather_info = {"weather": weather}
        result = json.dumps(weather_info)

        return result, None, None


class RequestRide(CustomTool):
    def __init__(self, config: dict, tool_schema: OpenAIFunctionToolSchema):
        super().__init__(config, tool_schema)

    @rollout_trace_op
    async def execute(self, instance_id: str, parameters: dict[str, Any], **kwargs) -> Tuple[str, float, dict]:
        return json.dumps({"request_status": "success"}), None, None


class TransportRecommendation(CustomTool):
    def __init__(self, config: dict, tool_schema: OpenAIFunctionToolSchema):
        super().__init__(config, tool_schema)

    @rollout_trace_op
    async def execute(self, instance_id: str, parameters: dict[str, Any], **kwargs) -> Tuple[str, float, dict]:
        return json.dumps({"status": "success"}), None, None


class SearchFlight(CustomTool):
    def __init__(self, config: dict, tool_schema: OpenAIFunctionToolSchema):
        super().__init__(config, tool_schema)

    @rollout_trace_op
    async def execute(self, instance_id: str, parameters: dict[str, Any], **kwargs) -> Tuple[str, float, dict]:
        flight_data = DATABASE["flight"]
        origin = parameters.get('origin', '')
        destination = parameters.get('destination', '')
        
        fligth_info = []
        for flight in flight_data.values():
            flight_ori, flight_des = flight["origin"], flight["destination"]
            if flight_ori == origin and flight_des == destination:
                fligth_info.append({k: v for k, v in flight.items() if k not in ["origin", "destination"]})
                
        return json.dumps(fligth_info), None, None


class SearchHotel(CustomTool):
    def __init__(self, config: dict, tool_schema: OpenAIFunctionToolSchema):
        super().__init__(config, tool_schema)

    @rollout_trace_op
    async def execute(self, instance_id: str, parameters: dict[str, Any], **kwargs) -> Tuple[str, float, dict]:
        hotel_data = DATABASE["hotel"]
        city = parameters.get('city', '')

        hotel_info = []
        for ht_data in hotel_data.values():
            if ht_data["city"] == city:
                hotel_info.append({k: v for k, v in ht_data.items() if k != "city"})
                
        return json.dumps(hotel_info), None, None


class BookFlight(CustomTool):
    def __init__(self, config: dict, tool_schema: OpenAIFunctionToolSchema):
        super().__init__(config, tool_schema)

    @rollout_trace_op
    async def execute(self, instance_id: str, parameters: dict[str, Any], **kwargs) -> Tuple[str, float, dict]:
        payment_method = parameters.get('payment_method', '')
        insurance = parameters.get('insurance', '')
        if payment_method not in ["credit_card", "PayPal", "apple_pay"]:
            return f"Error: Invalid payment_method: {payment_method}", None, None
        
        if insurance not in ["yes", "no"]:
            return f"Error: Invalid insurance: {insurance}", None, None
        
        book_info = {"book_status": "success"}
        return json.dumps(book_info), None, None


class BookHotel(CustomTool):
    def __init__(self, config: dict, tool_schema: OpenAIFunctionToolSchema):
        super().__init__(config, tool_schema)

    @rollout_trace_op
    async def execute(self, instance_id: str, parameters: dict[str, Any], **kwargs) -> Tuple[str, float, dict]:
        payment_method = parameters.get('payment_method', '')

        if payment_method not in ["credit_card", "PayPal", "apple_pay"]:
            return f"Error: Invalid payment_method: {payment_method}", None, None
        
        book_info = {"book_status": "success"}
        return json.dumps(book_info), None, None


class SearchMusic(CustomTool):
    def __init__(self, config: dict, tool_schema: OpenAIFunctionToolSchema):
        super().__init__(config, tool_schema)

    @rollout_trace_op
    async def execute(self, instance_id: str, parameters: dict[str, Any], **kwargs) -> Tuple[str, float, dict]:
        music_data = DATABASE["music"]
        genre = parameters.get('genre', '')
        artist = parameters.get('artist', '')

        music_info = []
        for music in music_data:
            if genre is not None and music.get("genre") != genre:
                continue
            
            if artist is not None and music.get("artist") != artist:
                continue
            
            music_info.append(music.get("music_name"))
        music_info = music_info[:3]

        return json.dumps(music_info), None, None
        

class SearchMovie(CustomTool):
    def __init__(self, config: dict, tool_schema: OpenAIFunctionToolSchema):
        super().__init__(config, tool_schema)

    @rollout_trace_op
    async def execute(self, instance_id: str, parameters: dict[str, Any], **kwargs) -> Tuple[str, float, dict]:
        movie_data = DATABASE["movie"]
        date = parameters.get('date', '')
        genre = parameters.get('genre', '')
        cinema = parameters.get('cinema', '')

        if date not in movie_data.keys():
            return f"Invalid date: {date}", None, None
        
        movie_info  = []
        for movie_item in movie_data[date]:
            if genre is not None and movie_item["genre"] != genre:
                continue
            
            if cinema is not None and cinema != movie_item["cinema"]:
                continue
            
            movie_info.append({"movie_id": movie_item["movie_id"], "movie_title": movie_item["title"]})
        
        return json.dumps(movie_info), None, None


class BookMovieTicket(CustomTool):
    def __init__(self, config: dict, tool_schema: OpenAIFunctionToolSchema):
        super().__init__(config, tool_schema)

    @rollout_trace_op
    async def execute(self, instance_id: str, parameters: dict[str, Any], **kwargs) -> Tuple[str, float, dict]:
        hall_type = parameters.get('hall_type', '')
        payment_method = parameters.get('payment_method', '')
        if payment_method not in ["credit_card", "PayPal", "apple_pay"]:
            return f"Error: Invalid payment_method: {payment_method}", None, None
        
        if hall_type not in ["standard", "IMAX"]:
            return f"Error: Invalid hall_type: {hall_type}", None, None
        
        book_info = {"book_status": "success"}
        return json.dumps(book_info), None, None
    

class OrderFoodDelivery(CustomTool):
    def __init__(self, config: dict, tool_schema: OpenAIFunctionToolSchema):
        super().__init__(config, tool_schema)

    @rollout_trace_op
    async def execute(self, instance_id: str, parameters: dict[str, Any], **kwargs) -> Tuple[str, float, dict]:
        delivery_speed = parameters.get('delivery_speed', '')
        need_cutlery = parameters.get('need_cutlery', '')
        if delivery_speed not in ["standard", "express"]:
            return f"Error: Invalid delivery_speed: {delivery_speed}", None, None
        
        if need_cutlery not in ["yes", "no"]:
            return f"Error: Invalid need_cutlery: {need_cutlery}", None, None
        
        book_info = {"order_status": "success"}
        return json.dumps(book_info), None, None


class SearchBeverageID(CustomTool):
    def __init__(self, config: dict, tool_schema: OpenAIFunctionToolSchema):
        super().__init__(config, tool_schema)

    @rollout_trace_op
    async def execute(self, instance_id: str, parameters: dict[str, Any], **kwargs) -> Tuple[str, float, dict]:
        city = parameters.get('city', '')

        beverage_data = DATABASE['beverage']
        if city not in beverage_data.keys():
            return f"Invalid city: {city}", None, None

        beverage_info = beverage_data[city]
        
        return json.dumps(beverage_info), None, None


class OrderBeverage(CustomTool):
    def __init__(self, config: dict, tool_schema: OpenAIFunctionToolSchema):
        super().__init__(config, tool_schema)

    @rollout_trace_op
    async def execute(self, instance_id: str, parameters: dict[str, Any], **kwargs) -> Tuple[str, float, dict]:
        order_info = {"order_status": "success"}
        
        return json.dumps(order_info), None, None


class EmailAssistant(CustomTool):
    def __init__(self, config: dict, tool_schema: OpenAIFunctionToolSchema):
        super().__init__(config, tool_schema)

    @rollout_trace_op
    async def execute(self, instance_id: str, parameters: dict[str, Any], **kwargs) -> Tuple[str, float, dict]:
        action = parameters.get('action', 'receive')
        subject = parameters.get('subject', '')
        recipient = parameters.get('recipient', '')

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

        return json.dumps(response), None, None


class TranslationTool(CustomTool):
    def __init__(self, config: dict, tool_schema: OpenAIFunctionToolSchema):
        super().__init__(config, tool_schema)

    @rollout_trace_op
    async def execute(self, instance_id: str, parameters: dict[str, Any], **kwargs) -> Tuple[str, float, dict]:
        source_language = parameters.get('source_language', 'English')
        target_language = parameters.get('target_language', 'English')
        text = parameters.get('text', 'hello')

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
        return json.dumps(translation_result), None, None


class PushNotification(CustomTool):
    def __init__(self, config: dict, tool_schema: OpenAIFunctionToolSchema):
        super().__init__(config, tool_schema)

    @rollout_trace_op
    async def execute(self, instance_id: str, parameters: dict[str, Any], **kwargs) -> Tuple[str, float, dict]:
        recipient = parameters.get('recipient', '')
        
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
        return json.dumps(push_notifications), None, None


class GetLatestMessages(CustomTool):
    def __init__(self, config: dict, tool_schema: OpenAIFunctionToolSchema):
        super().__init__(config, tool_schema)

    @rollout_trace_op
    async def execute(self, instance_id: str, parameters: dict[str, Any], **kwargs) -> Tuple[str, float, dict]:
        message_type = parameters.get('message_type', 'text')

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
        return json.dumps(latest_messages), None, None


class CourseSearch(CustomTool):
    def __init__(self, config: dict, tool_schema: OpenAIFunctionToolSchema):
        super().__init__(config, tool_schema)

    @rollout_trace_op
    async def execute(self, instance_id: str, parameters: dict[str, Any], **kwargs) -> Tuple[str, float, dict]:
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
        return json.dumps(course_list), None, None


class HomeworkChecker(CustomTool):
    def __init__(self, config: dict, tool_schema: OpenAIFunctionToolSchema):
        super().__init__(config, tool_schema)

    @rollout_trace_op
    async def execute(self, instance_id: str, parameters: dict[str, Any], **kwargs) -> Tuple[str, float, dict]:
        feedback = {
            "score": 85,
            "comments": [
                "The introduction is clear and well-written.",
                "Consider adding more evidence to support your main argument.",
                "Grammar and punctuation are mostly correct, but there are a few minor errors."
            ],
            "suggestions": "Focus on providing concrete examples in the body paragraphs and avoid vague statements."
        }
        return json.dumps(feedback), None, None


class ExamPractice(CustomTool):
    def __init__(self, config: dict, tool_schema: OpenAIFunctionToolSchema):
        super().__init__(config, tool_schema)

    @rollout_trace_op
    async def execute(self, instance_id: str, parameters: dict[str, Any], **kwargs) -> Tuple[str, float, dict]:
        subject = parameters.get('subject', '')
        difficulty = parameters.get('difficulty', 'medium')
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
        }), None, None


class VocabularyTrainer(CustomTool):
    def __init__(self, config: dict, tool_schema: OpenAIFunctionToolSchema):
        super().__init__(config, tool_schema)

    @rollout_trace_op
    async def execute(self, instance_id: str, parameters: dict[str, Any], **kwargs) -> Tuple[str, float, dict]:
        language = parameters.get('language', 'English')
        level = parameters.get('level', 'Intermediate')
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
        }), None, None


class GetStockInfo(CustomTool):
    def __init__(self, config: dict, tool_schema: OpenAIFunctionToolSchema):
        super().__init__(config, tool_schema)

    @rollout_trace_op
    async def execute(self, instance_id: str, parameters: dict[str, Any], **kwargs) -> Tuple[str, float, dict]:
        ticker = parameters.get('ticker', '')
        stock_data = {
            "ticker": ticker,
            "current_price": 150.25,
            "open_price": 148.50,
            "high_price": 152.30,
            "low_price": 147.80,
            "price_change": 2.25,
            "percentage_change": 1.52,
            "market_cap": 1200000000000,
            "pe_ratio": 25.3,
            "volume": 5000000,
            "historical_prices": [
                {"date": "2025-02-04", "price": 150.25},
                {"date": "2025-02-03", "price": 148.50},
                {"date": "2025-02-02", "price": 151.00}
            ]
        }
        return json.dumps(stock_data), None, None


class LoanRepaymentCalculator(CustomTool):
    def __init__(self, config: dict, tool_schema: OpenAIFunctionToolSchema):
        super().__init__(config, tool_schema)

    @rollout_trace_op
    async def execute(self, instance_id: str, parameters: dict[str, Any], **kwargs) -> Tuple[str, float, dict]:
        loan_amount = parameters.get('loan_amount', 1200)
        interest_rate = parameters.get('interest_rate', 1)
        loan_term_years = parameters.get('loan_term_years', 1)
        monthly_interest_rate = interest_rate / 12 / 100
        number_of_months = loan_term_years * 12
        monthly_payment = (
            loan_amount * monthly_interest_rate
        ) / (1 - (1 + monthly_interest_rate) ** -number_of_months)
        
        repayment_schedule = []
        remaining_balance = loan_amount
        for month in range(1, number_of_months + 1):
            interest_payment = remaining_balance * monthly_interest_rate
            principal_payment = monthly_payment - interest_payment
            remaining_balance -= principal_payment
            repayment_schedule.append({
                "month": month,
                "principal_payment": round(principal_payment, 2),
                "interest_payment": round(interest_payment, 2),
                "remaining_balance": round(remaining_balance, 2)
            })
        
        return json.dumps({
            "monthly_payment": round(monthly_payment, 2),
            "repayment_schedule": repayment_schedule
        }), None, None


class CurrencyConverter(CustomTool):
    def __init__(self, config: dict, tool_schema: OpenAIFunctionToolSchema):
        super().__init__(config, tool_schema)

    @rollout_trace_op
    async def execute(self, instance_id: str, parameters: dict[str, Any], **kwargs) -> Tuple[str, float, dict]:
        from_currency = parameters.get('from_currency', 'USD')
        to_currency = parameters.get('to_currency', 'EUR')
        amount = parameters.get('amount', 0.1)

        exchange_rate = {
            "USD_EUR": 0.85,
            "EUR_USD": 1.18,
            "USD_GBP": 0.75,
            "GBP_USD": 1.33
        }

        conversion_key = f"{from_currency}_{to_currency}"
        rate = exchange_rate.get(conversion_key, 1.0)

        converted_amount = amount * rate
        return json.dumps({
            "from_currency": from_currency,
            "to_currency": to_currency,
            "amount": amount,
            "converted_amount": round(converted_amount, 2),
            "exchange_rate": rate
        }), None, None


class InvestmentReturnCalculator(CustomTool):
    def __init__(self, config: dict, tool_schema: OpenAIFunctionToolSchema):
        super().__init__(config, tool_schema)

    @rollout_trace_op
    async def execute(self, instance_id: str, parameters: dict[str, Any], **kwargs) -> Tuple[str, float, dict]:
        initial_investment = parameters.get('initial_investment', 1)
        annual_return_rate = parameters.get('annual_return_rate', 1)
        investment_years = parameters.get('investment_years', 1)

        final_value = initial_investment * ((1 + annual_return_rate / 100) ** investment_years)
        return json.dumps({
            "initial_investment": initial_investment,
            "annual_return_rate": annual_return_rate,
            "investment_years": investment_years,
            "final_value": round(final_value, 2),
            "total_return": round(final_value - initial_investment, 2)
        }), None, None


class GetLoanInterestRates(CustomTool):
    def __init__(self, config: dict, tool_schema: OpenAIFunctionToolSchema):
        super().__init__(config, tool_schema)

    @rollout_trace_op
    async def execute(self, instance_id: str, parameters: dict[str, Any], **kwargs) -> Tuple[str, float, dict]:
        loan_type = parameters.get('loan_type', 'personal')
        interest_rates = {
            "personal": 5.5,
            "mortgage": 3.8,
            "auto": 4.2,
            "student": 4.5
        }

        rate = interest_rates.get(loan_type, 5.0)
        return json.dumps({
            "loan_type": loan_type,
            "interest_rate": rate
        }), None, None


class GameRecommendation(CustomTool):
    def __init__(self, config: dict, tool_schema: OpenAIFunctionToolSchema):
        super().__init__(config, tool_schema)

    @rollout_trace_op
    async def execute(self, instance_id: str, parameters: dict[str, Any], **kwargs) -> Tuple[str, float, dict]:
        min_rating = parameters.get('min_rating', 4.0)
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
        
        return json.dumps(recommended_games), None, None


class PlayerStatsQuery(CustomTool):
    def __init__(self, config: dict, tool_schema: OpenAIFunctionToolSchema):
        super().__init__(config, tool_schema)

    @rollout_trace_op
    async def execute(self, instance_id: str, parameters: dict[str, Any], **kwargs) -> Tuple[str, float, dict]:
        game_name = parameters.get('game_name', 'Overwatch')
        player_id = parameters.get('player_id', '1003')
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
        
        return json.dumps(player_stats), None, None


class MultiplayerMatchmaking(CustomTool):
    def __init__(self, config: dict, tool_schema: OpenAIFunctionToolSchema):
        super().__init__(config, tool_schema)

    @rollout_trace_op
    async def execute(self, instance_id: str, parameters: dict[str, Any], **kwargs) -> Tuple[str, float, dict]:
        game_name = parameters.get('game_name', "Overwatch")
        skill_level = parameters.get('skill_level', "Bronze")
        available_time = parameters.get('available_time', "1 hour")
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
        
        return json.dumps(match_info), None, None


class HealthAdvice(CustomTool):
    def __init__(self, config: dict, tool_schema: OpenAIFunctionToolSchema):
        super().__init__(config, tool_schema)

    @rollout_trace_op
    async def execute(self, instance_id: str, parameters: dict[str, Any], **kwargs) -> Tuple[str, float, dict]:
        result =  {
            "diet_advice": "Maintain a balanced diet rich in vegetables, whole grains, and lean proteins. Limit intake of added sugars, saturated fats, and processed foods. Choose high-fiber, low-glycemic fruits such as apples and berries. Avoid sugary drinks and monitor carbohydrate intake to help regulate blood sugar levels.",
            "exercise_advice": "Engage in at least 150 minutes of moderate-intensity aerobic exercise per week, such as brisk walking, swimming, or cycling. Always monitor your blood sugar before and after exercise, and avoid strenuous activity when fasting.",
            "medication_advice": "Take prescribed medications, such as insulin or oral hypoglycemics, as directed by your healthcare provider. Regularly check your blood glucose levels and keep a record to share with your doctor for medication adjustments.",
            "lifestyle_advice": "Maintain a regular sleep schedule and manage stress through relaxation techniques like meditation or yoga. Avoid smoking and limit alcohol consumption to reduce the risk of complications. Schedule routine check-ups for your eyes, feet, and kidney function to detect any diabetes-related complications early.",
            "reminder": "These recommendations are for informational purposes only. Please consult your healthcare provider for a personalized treatment plan. If you experience symptoms such as dizziness, confusion, or severe hypoglycemia, seek medical attention immediately."
        }

        return json.dumps(result), None, None


class ExerciseRecommendation(CustomTool):
    def __init__(self, config: dict, tool_schema: OpenAIFunctionToolSchema):
        super().__init__(config, tool_schema)

    @rollout_trace_op
    async def execute(self, instance_id: str, parameters: dict[str, Any], **kwargs) -> Tuple[str, float, dict]:
        result =  {
            "exercises": [
                "Brisk walking for 20-30 minutes, 3-5 times a week.",
                "Gentle stretching or yoga to improve flexibility.",
                "Low-impact aerobic activities such as cycling or swimming.",
                "Light resistance training with supervision."
            ],
            "note": "Avoid high-intensity workouts and consult your doctor before starting any new exercise program."
        }

        return json.dumps(result), None, None


class DailyWaterIntake(CustomTool):
    def __init__(self, config: dict, tool_schema: OpenAIFunctionToolSchema):
        super().__init__(config, tool_schema)

    @rollout_trace_op
    async def execute(self, instance_id: str, parameters: dict[str, Any], **kwargs) -> Tuple[str, float, dict]:
        
        result =  {"water_intake": "500 ml"}
        return json.dumps(result), None, None


class SleepDuration(CustomTool):
    def __init__(self, config: dict, tool_schema: OpenAIFunctionToolSchema):
        super().__init__(config, tool_schema)

    @rollout_trace_op
    async def execute(self, instance_id: str, parameters: dict[str, Any], **kwargs) -> Tuple[str, float, dict]:
        result = {"sleep_duration": "8h 14min"}
        return json.dumps(result), None, None


class SleepQualityChecker(CustomTool):
    def __init__(self, config: dict, tool_schema: OpenAIFunctionToolSchema):
        super().__init__(config, tool_schema)

    @rollout_trace_op
    async def execute(self, instance_id: str, parameters: dict[str, Any], **kwargs) -> Tuple[str, float, dict]:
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
        return json.dumps(result), None, None


class RecipeSearch(CustomTool):
    def __init__(self, config: dict, tool_schema: OpenAIFunctionToolSchema):
        super().__init__(config, tool_schema)

    @rollout_trace_op
    async def execute(self, instance_id: str, parameters: dict[str, Any], **kwargs) -> Tuple[str, float, dict]:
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
        return json.dumps(recipe_results), None, None


class NutritionAnalysis(CustomTool):
    def __init__(self, config: dict, tool_schema: OpenAIFunctionToolSchema):
        super().__init__(config, tool_schema)

    @rollout_trace_op
    async def execute(self, instance_id: str, parameters: dict[str, Any], **kwargs) -> Tuple[str, float, dict]:
        food_item = parameters.get('food_item', 'Spaghetti Bolognese')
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


class SearchNews(CustomTool):
    def __init__(self, config: dict, tool_schema: OpenAIFunctionToolSchema):
        super().__init__(config, tool_schema)

    @rollout_trace_op
    async def execute(self, instance_id: str, parameters: dict[str, Any], **kwargs) -> Tuple[str, float, dict]:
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
        return json.dumps(news_results), None, None


class GetTopHeadlines(CustomTool):
    def __init__(self, config: dict, tool_schema: OpenAIFunctionToolSchema):
        super().__init__(config, tool_schema)

    @rollout_trace_op
    async def execute(self, instance_id: str, parameters: dict[str, Any], **kwargs) -> Tuple[str, float, dict]:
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
        return json.dumps(top_headlines), None, None
    

class GetNewsSummary(CustomTool):
    def __init__(self, config: dict, tool_schema: OpenAIFunctionToolSchema):
        super().__init__(config, tool_schema)

    @rollout_trace_op
    async def execute(self, instance_id: str, parameters: dict[str, Any], **kwargs) -> Tuple[str, float, dict]:
        topic = parameters.get('topic', 'artificial intelligence')
        summary_result = {
            "topic": topic,
            "summary": (
                "AI technology is advancing rapidly, with new tools emerging across healthcare, "
                "finance, and education. Major companies are investing heavily in innovation."
            ),
            "last_updated": "2025-09-04"
        }
        return json.dumps(summary_result)


class SearchProducts(CustomTool):
    def __init__(self, config: dict, tool_schema: OpenAIFunctionToolSchema):
        super().__init__(config, tool_schema)

    @rollout_trace_op
    async def execute(self, instance_id: str, parameters: dict[str, Any], **kwargs) -> Tuple[str, float, dict]:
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
        return json.dumps(product_results), None, None


class GetTrendingProducts(CustomTool):
    def __init__(self, config: dict, tool_schema: OpenAIFunctionToolSchema):
        super().__init__(config, tool_schema)

    @rollout_trace_op
    async def execute(self, instance_id: str, parameters: dict[str, Any], **kwargs) -> Tuple[str, float, dict]:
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
        return json.dumps(trending_products), None, None


class CheckProductAvailability(CustomTool):
    def __init__(self, config: dict, tool_schema: OpenAIFunctionToolSchema):
        super().__init__(config, tool_schema)

    @rollout_trace_op
    async def execute(self, instance_id: str, parameters: dict[str, Any], **kwargs) -> Tuple[str, float, dict]:
        product_name = parameters.get('product_name', 'iPhone 15')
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


class GetProductDetails(CustomTool):
    def __init__(self, config: dict, tool_schema: OpenAIFunctionToolSchema):
        super().__init__(config, tool_schema)

    @rollout_trace_op
    async def execute(self, instance_id: str, parameters: dict[str, Any], **kwargs) -> Tuple[str, float, dict]:
        product_name = parameters.get('product_name', "iPhone 15 Pro")
        product_details = {
            "name": product_name,
            "price": 999.99,
            "category": "electronics",
            "description": "A high-end smartphone with advanced camera features and 5G connectivity.",
            "availability": "in stock"
        }
        return json.dumps(product_details), None, None


class SubwayRouteSearch(CustomTool):
    def __init__(self, config: dict, tool_schema: OpenAIFunctionToolSchema):
        super().__init__(config, tool_schema)

    @rollout_trace_op
    async def execute(self, instance_id: str, parameters: dict[str, Any], **kwargs) -> Tuple[str, float, dict]:
        start_station = parameters.get('start_station', '')
        end_station = parameters.get('end_station', '')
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
        return json.dumps(route_info), None, None
