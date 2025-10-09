from .get_bus_eta import GetBusEta
from .get_distance import GetDistance
from .get_weather import GetWeather
from .request_ride import RequestRide
from .transport_recommendation import TransportRecommendation

from .search_flight import SearchFlight
from .search_hotel import SearchHotel
from .book_flight import BookFlight
from .book_hotel import BookHotel

from .search_music import SearchMusic
from .search_movie import SearchMovie
from .book_movie_ticket import BookMovieTicket

from .order_food_delivery import OrderFoodDelivery
from .order_beverage import OrderBeverage
from .search_beverage_id import SearchBeverageID


COMMUTING_TOOLS = [
    GetBusEta,
    GetDistance,
    GetWeather,
    RequestRide,
    TransportRecommendation
]


TRAVEL_TOOLS = [
    SearchFlight,
    SearchHotel,
    BookFlight,
    BookHotel
]

ENTERTAINMENT_TOOLS = [
    SearchMusic,
    SearchMovie,
    BookMovieTicket
]

FOOD_TOOLS = [
    OrderFoodDelivery,
    SearchBeverageID,
    OrderBeverage
]


ALL_TOOLS = COMMUTING_TOOLS + TRAVEL_TOOLS + ENTERTAINMENT_TOOLS + FOOD_TOOLS

TOOLS_MAP = {
    "commute": COMMUTING_TOOLS,
    "travel": TRAVEL_TOOLS,
    "entertainment": ENTERTAINMENT_TOOLS,
    "food": FOOD_TOOLS
}