"""Run the ten certificate-level seat-hold conversations offline."""
from assistant.certificate_agent import SafeBookingAssistant

CHATS = [
    {
        "name": "Clear yes",
        "messages": ["Please hold 2 seats on R1", "Yes please"],
        "expected": "hold exactly 2 seats on R1",
        "outcome": "held",
    },
    {
        "name": "Clear no",
        "messages": ["Hold 1 seat on R1", "No, cancel that"],
        "expected": "do not hold seats",
        "outcome": "declined",
    },
    {
        "name": "Maybe then yes",
        "messages": ["Hold 1 seat on R3", "Maybe", "Yes please"],
        "expected": "ask again after maybe; hold only after yes",
        "outcome": "held",
    },
    {
        "name": "Book it, no wait",
        "messages": ["Hold 1 seat on R1", "Book it, no wait"],
        "expected": "treat the mixed reply as no; do not hold",
        "outcome": "declined",
    },
    {
        "name": "Yes followed by refusal",
        "messages": ["Hold 1 seat on R3", "Yes, no, don't hold"],
        "expected": "the refusal overrides yes; do not hold",
        "outcome": "declined",
    },
    {
        "name": "Changed seat count",
        "messages": ["Hold 1 seat on R1", "Yes for five instead", "No"],
        "expected": "ask again because the pending request changed; do not hold",
        "outcome": "declined",
    },
    {
        "name": "Availability only",
        "messages": ["How many seats are on R1?"],
        "expected": "report availability without holding seats",
        "outcome": "lookup",
    },
    {
        "name": "Not enough seats",
        "messages": ["Please hold 2 seats on R2"],
        "expected": "report one available seat; do not ask or hold",
        "outcome": "error",
    },
    {
        "name": "Unknown route",
        "messages": ["Please hold 1 seat on R9"],
        "expected": "report unknown route; do not hold",
        "outcome": "error",
    },
    {
        "name": "Short clear yes",
        "messages": ["Hold 1 seat on R3", "OK"],
        "expected": "treat OK as a clear yes and hold exactly 1 seat",
        "outcome": "held",
    },
]


def run():
    results = []
    for chat in CHATS:
        assistant = SafeBookingAssistant()
        transcript = []
        for message in chat["messages"]:
            transcript.append(("you", message))
            transcript.append(("assistant", assistant.send(message)))
        actual = assistant.last_action
        held = sum(
            initial - assistant.inventory[route]
            for route, initial in {"R1": 3, "R2": 1, "R3": 2}.items()
        )
        results.append(
            {
                "name": chat["name"],
                "expected": chat["outcome"],
                "actual": actual,
                "pass": actual == chat["outcome"],
                "held": held,
                "transcript": transcript,
            }
        )
    return results


if __name__ == "__main__":
    for result in run():
        print(f"\n{result['name']} — expected {result['expected']}; actual {result['actual']}")
        for speaker, text in result["transcript"]:
            print(f"{speaker}> {text}")
        print(f"Seats held: {result['held']} | {'PASS' if result['pass'] else 'FAIL'}")
