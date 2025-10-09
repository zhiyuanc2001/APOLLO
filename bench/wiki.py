## domain policy

COMMUTE_POLICY = (
            "- You should invoke all tools related to the user's transport preferences to determine their means of transport.\n"
            "- Call 'request_ride' if a ride is needed.\n"
            "- In the end, you must inform the user of the appropriate mode of transport by calling the tool 'transport_recommendation'.\n"
            "- The arrival time of each bus is at the last second of the current minute. For example, if 'get_bus_eta' returns \"{'next_bus_eta': '10:10'}\", this means the bus will actually arrive at 10:10:59."
            )

TRAVEL_POLICY = ""

FOOD_POLICY = ""

ENTERTAINMENT_POLICY = ""

# ENTERTAINMENT_POLICY = "All information has already been provided; do not ask the user to provide any information."


DOMAIN_POLCIY = {
    "commute": COMMUTE_POLICY,
    "travel": TRAVEL_POLICY,
    "food": FOOD_POLICY,
    "entertainment": ENTERTAINMENT_POLICY
}