import unittest
from datetime import date

from grounded_qa import (
    GroundedSearch,
    REFUSAL,
    TODAY,
    load_notices,
    load_questions,
    run_questions,
)


class NoticeValidityTests(unittest.TestCase):
    def test_only_active_notices_started_today_are_searchable(self):
        records = load_notices()
        search = GroundedSearch(records)
        self.assertEqual(
            {row["number"] for row in search.records},
            {"N02", "N04", "N26", "N33", "N34"},
        )

    def test_future_notice_is_not_valid_yet(self):
        row = next(r for r in load_notices() if r["number"] == "N25")
        self.assertFalse(row["valid_today"])
        self.assertGreater(date.fromisoformat(row["start_date"]), TODAY)

    def test_replaced_withdrawn_plan_and_draft_are_excluded(self):
        search = GroundedSearch()
        numbers = {row["number"] for row in search.records}
        self.assertTrue({"N03", "N27", "N28", "N29"}.isdisjoint(numbers))


class RetrievalTests(unittest.TestCase):
    def test_answer_quotes_a_sentence_and_cites_valid_notice(self):
        result = GroundedSearch().answer("What is the bicycle fare on all routes now?")
        self.assertEqual(result["notice_number"], "N02")
        self.assertIn("Rs 15", result["source_sentence"])
        self.assertTrue(result["answer"].endswith("[N02]"))

    def test_source_sentence_answers_question(self):
        result = GroundedSearch().answer("How often does the free bus from Mathurghat to Belghat run?")
        self.assertIn("every 30 minutes", result["source_sentence"])
        self.assertEqual(result["notice_number"], "N26")

    def test_unmatched_query_refuses_with_required_text(self):
        result = GroundedSearch().answer("Will it rain tomorrow?")
        self.assertEqual(result["answer"], REFUSAL)
        self.assertEqual(result["outcome"], "refused")

    def test_two_weak_matches_fall_below_the_refusal_limit(self):
        search = GroundedSearch()
        for question in (
            "Are the new electric boats already running on R1?",
            "Will it rain tomorrow?",
        ):
            result = search.answer(question)
            self.assertLess(result["score"], search.similarity_limit)
            self.assertEqual(result["answer"], REFUSAL)

    def test_unsupported_route_and_date_are_refused(self):
        result = GroundedSearch().answer("What time is the first R4 boat on 5 December 2026?")
        self.assertEqual(result["answer"], REFUSAL)

    def test_all_ten_questions_match_expected_notice_or_refusal(self):
        results = run_questions()
        self.assertEqual(len(results), 10)
        self.assertEqual(sum(r["outcome"] == "right notice" for r in results), 7)
        self.assertEqual(sum(r["outcome"] == "rightly I do not know" for r in results), 3)
        self.assertFalse(any(r["outcome"] in {"wrong notice", "wrong refusal"} for r in results))


if __name__ == "__main__":
    unittest.main()
