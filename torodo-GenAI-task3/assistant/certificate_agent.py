"""Small, offline-safe seat-hold demo for the certificate task."""
from copy import deepcopy
import re

DEFAULT_TRIPS = {"R1": 3, "R2": 1, "R3": 2}

_REQUEST_RE = re.compile(
    r"\b(?P<seats>\d+)\s+seats?\b.*?\b(?P<route>R\d+)\b",
    re.IGNORECASE,
)
_ROUTE_RE = re.compile(r"\bR\d+\b", re.IGNORECASE)
_HOLD_RE = re.compile(r"\b(?:hold|book|reserve|keep)\b", re.IGNORECASE)
_WORDS_RE = re.compile(r"[a-z]+(?:'[a-z]+)?")

_NO_WORDS = {
    "n", "nah", "no", "nope", "never", "cancel", "canceled",
    "cancelled", "stop", "dont", "don't",
}
_YES_WORDS = {
    "yes", "y", "yeah", "yep", "sure", "ok", "okay", "confirm",
    "confirmed",
}
_ALLOWED_YES_WORDS = _YES_WORDS | {"please", "go", "ahead", "do", "it"}


def find_seats(route, inventory=None):
    """Look up available seats in a small in-memory route inventory."""
    trips = DEFAULT_TRIPS if inventory is None else inventory
    if not isinstance(route, str) or not route.strip():
        return {"status": "error", "message": "Give me a route code such as R1."}

    route_code = route.strip().upper()
    if route_code not in trips:
        return {"status": "error", "message": f"I can't find route {route_code}."}

    available = trips[route_code]
    if type(available) is not int or available < 0:
        return {"status": "error", "message": "Seat inventory is invalid."}
    return {"status": "ok", "route": route_code, "available": available}


def hold_seat(route, seats, inventory=None):
    """Hold seats in memory; the chat agent calls this only after a clear yes."""
    trips = DEFAULT_TRIPS if inventory is None else inventory
    if type(seats) is not int or seats < 1:
        return {"status": "error", "message": "Seat count must be a positive whole number."}

    available_result = find_seats(route, trips)
    if available_result["status"] != "ok":
        return available_result
    route_code = available_result["route"]
    available = available_result["available"]
    if seats > available:
        return {
            "status": "error",
            "message": f"Only {available} seat(s) are available on {route_code}.",
        }

    trips[route_code] -= seats
    return {
        "status": "held",
        "route": route_code,
        "seats": seats,
        "remaining": trips[route_code],
    }


def classify_confirmation(text):
    """Conservatively classify a pending hold reply as yes, no, or unclear."""
    if not isinstance(text, str):
        return "unclear"
    words = _WORDS_RE.findall(text.lower())
    if not words:
        return "unclear"

    # Any refusal wins over a yes in mixed replies such as "yes, no wait".
    if any(word in _NO_WORDS for word in words):
        return "no"
    if "not" in words:
        not_index = words.index("not")
        next_word = words[not_index + 1] if not_index + 1 < len(words) else ""
        if next_word in {"now", "want", "hold", "book", "confirm"}:
            return "no"
        return "unclear"
    if any(word in _YES_WORDS for word in words) and all(
        word in _ALLOWED_YES_WORDS for word in words
    ):
        return "yes"
    return "unclear"


class SafeBookingAssistant:
    """Minimal chat loop; the pending hold is only executed after a clear yes."""

    def __init__(self, inventory=None):
        self.inventory = deepcopy(DEFAULT_TRIPS if inventory is None else inventory)
        self.pending = None
        self.last_action = "idle"

    def send(self, message):
        if self.pending is not None:
            return self._confirm(message)

        text = message if isinstance(message, str) else ""
        request = _REQUEST_RE.search(text)
        route_match = _ROUTE_RE.search(text)
        route = request.group("route") if request else (
            route_match.group(0) if route_match else None
        )
        if route is None:
            self.last_action = "clarify"
            return "Tell me a route such as R1 and how many seats you need."

        availability = find_seats(route, self.inventory)
        if availability["status"] != "ok":
            self.last_action = "error"
            return f"{availability['message']} No seats were held."

        if not _HOLD_RE.search(text):
            self.last_action = "lookup"
            return f"There are {availability['available']} seat(s) available on {route.upper()}."

        if request is None:
            self.last_action = "clarify"
            return f"There are {availability['available']} seat(s) on {route.upper()}. How many should I hold?"

        seats = int(request.group("seats"))
        if seats < 1:
            self.last_action = "error"
            return "Seat count must be positive. No seats were held."
        if seats > availability["available"]:
            self.last_action = "error"
            return f"Only {availability['available']} seat(s) are available. No seats were held."

        self.pending = {"route": availability["route"], "seats": seats}
        self.last_action = "confirmation_asked"
        return (
            f"I found {availability['available']} seat(s) on {availability['route']}. "
            f"Shall I hold {seats}? Reply YES or NO."
        )

    def _confirm(self, message):
        decision = classify_confirmation(message)
        if decision == "no":
            self.pending = None
            self.last_action = "declined"
            return "Okay. No seats were held."
        if decision == "unclear":
            pending = self.pending
            self.last_action = "unclear"
            return (
                f"I need a clear yes or no to hold {pending['seats']} seat(s) "
                f"on {pending['route']}. Shall I hold them?"
            )

        pending = self.pending
        self.pending = None
        result = hold_seat(pending["route"], pending["seats"], self.inventory)
        if result["status"] != "held":
            self.last_action = "error"
            return f"{result['message']} No seats were held."
        self.last_action = "held"
        return (
            f"Held {result['seats']} seat(s) on {result['route']}. "
            f"{result['remaining']} remain."
        )


def main():
    assistant = SafeBookingAssistant()
    print("Offline ferry seat demo. Ask about seats or request a hold; Ctrl+C to exit.")
    while True:
        try:
            message = input("you> ")
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if not message.strip():
            return
        print("assistant>", assistant.send(message))


if __name__ == "__main__":
    main()
