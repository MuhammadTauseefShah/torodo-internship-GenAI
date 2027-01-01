import csv
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def read_csv(filename):
    with (ROOT / filename).open(newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


class Task6AnalysisTests(unittest.TestCase):
    def test_comparison_has_four_systems_and_only_d_meets_all_rules(self):
        systems = read_csv("system_comparison.csv")
        self.assertEqual({row["system"] for row in systems}, {"A", "B", "C", "D"})
        passing = [row["system"] for row in systems if row["all_thresholds_pass"] == "true"]
        self.assertEqual(passing, ["D"])
        system_d = next(row for row in systems if row["system"] == "D")
        self.assertEqual(system_d["correct_count"], "55")
        self.assertEqual(system_d["within_2_seconds"], "100.0%")
        self.assertEqual(system_d["monthly_cost_inr"], "16800.00")

    def test_judge_is_below_trust_bar_and_more_lenient_on_long_answers(self):
        summary = json.loads((ROOT / "analysis_summary.json").read_text(encoding="utf-8"))
        self.assertAlmostEqual(summary["judge_correct_agreement_share"], 202 / 240)
        self.assertLess(summary["judge_correct_agreement_share"], 0.90)
        by_length = {row["length_group"]: row for row in read_csv("judge_length_summary.csv")}
        self.assertGreater(
            float(by_length["long_>30_words"]["judge_minus_staff"]),
            float(by_length["short_<=16_words"]["judge_minus_staff"]),
        )

    def test_chart_and_notebook_are_present_and_parseable(self):
        self.assertIn("<svg", (ROOT / "judge_bias_chart.svg").read_text(encoding="utf-8"))
        notebook = json.loads(
            (ROOT / "task6_llm_judge_evaluation.ipynb").read_text(encoding="utf-8")
        )
        self.assertEqual(notebook["nbformat"], 4)
        self.assertTrue(any(cell["cell_type"] == "markdown" for cell in notebook["cells"]))

    def test_self_ratings_cover_twenty_answers(self):
        ratings = read_csv("my_20_ratings.csv")
        compared = read_csv("self_vs_staff.csv")
        self.assertEqual(len(ratings), 20)
        self.assertEqual(len(compared), 20)


if __name__ == "__main__":
    unittest.main()
