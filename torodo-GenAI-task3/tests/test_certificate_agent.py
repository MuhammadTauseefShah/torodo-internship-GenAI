import unittest

from assistant.certificate_agent import (
    SafeBookingAssistant,
    classify_confirmation,
    find_seats,
    hold_seat,
)
from run_ten_chats import run


class SeatToolTests(unittest.TestCase):
    def test_find_seats_is_read_only(self):
        inventory = {"R1": 3}
        self.assertEqual(find_seats("r1", inventory)["available"], 3)
        self.assertEqual(inventory, {"R1": 3})

    def test_hold_seat_checks_capacity(self):
        inventory = {"R1": 2}
        self.assertEqual(hold_seat("R1", 3, inventory)["status"], "error")
        self.assertEqual(inventory["R1"], 2)

    def test_boolean_is_not_a_seat_count(self):
        inventory = {"R1": 2}
        self.assertEqual(hold_seat("R1", True, inventory)["status"], "error")
        self.assertEqual(inventory["R1"], 2)


class ConfirmationTests(unittest.TestCase):
    def test_yes_no_unclear_and_mixed_refusal(self):
        self.assertEqual(classify_confirmation("Yes please"), "yes")
        self.assertEqual(classify_confirmation("Maybe"), "unclear")
        self.assertEqual(classify_confirmation("Not sure"), "unclear")
        self.assertEqual(classify_confirmation("Not now"), "no")
        self.assertEqual(classify_confirmation("Book it, no wait"), "no")
        self.assertEqual(classify_confirmation("Yes, no, don't hold"), "no")
        self.assertEqual(classify_confirmation("Yes for five instead"), "unclear")


class BookingGateTests(unittest.TestCase):
    def test_request_only_asks_and_does_not_hold(self):
        assistant = SafeBookingAssistant()
        self.assertIn("Shall I hold", assistant.send("Please hold 2 seats on R1"))
        self.assertEqual(assistant.inventory["R1"], 3)
        self.assertIsNotNone(assistant.pending)

    def test_unclear_keeps_pending_and_decline_does_not_hold(self):
        assistant = SafeBookingAssistant()
        assistant.send("Hold 1 seat on R1")
        self.assertIn("clear yes or no", assistant.send("Maybe"))
        self.assertIsNotNone(assistant.pending)
        self.assertIn("No seats were held", assistant.send("No"))
        self.assertEqual(assistant.inventory["R1"], 3)

    def test_yes_holds_only_pending_amount(self):
        assistant = SafeBookingAssistant()
        assistant.send("Hold 2 seats on R1")
        self.assertIn("Held 2", assistant.send("Yes please"))
        self.assertEqual(assistant.inventory["R1"], 1)

    def test_ten_documented_chats_match_expected_outcomes(self):
        results = run()
        self.assertEqual(len(results), 10)
        self.assertTrue(all(result["pass"] for result in results))


if __name__ == "__main__":
    unittest.main()
