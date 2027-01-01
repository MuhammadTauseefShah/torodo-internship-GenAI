import csv
import json
import math
import statistics
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent
SYSTEMS = ("A", "B", "C", "D")
MONTHLY_QUESTIONS = 40_000
BUDGET_INR = 22_000


def load_csv(filename):
    with (ROOT / filename).open(newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def write_csv(filename, fields, rows):
    with (ROOT / filename).open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def wilson_interval(successes, count):
    z = 1.96
    proportion = successes / count
    denominator = 1 + z * z / count
    center = (proportion + z * z / (2 * count)) / denominator
    margin = z * math.sqrt(
        proportion * (1 - proportion) / count + z * z / (4 * count * count)
    ) / denominator
    return center - margin, center + margin


def format_table(rows, fields):
    widths = {
        field: max(len(field), *(len(str(row[field])) for row in rows))
        for field in fields
    }
    header = "| " + " | ".join(field.ljust(widths[field]) for field in fields) + " |"
    separator = "|" + "|".join("-" * (widths[field] + 2) for field in fields) + "|"
    body = [
        "| " + " | ".join(str(row[field]).ljust(widths[field]) for field in fields) + " |"
        for row in rows
    ]
    return "\n".join((header, separator, *body))


def svg_chart(groups):
    width, height = 780, 430
    left, top, plot_width, plot_height = 88, 52, 630, 290
    bottom = top + plot_height
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="white"/>',
        '<text x="390" y="28" text-anchor="middle" font-family="sans-serif" font-size="19">Judge score vs staff average by answer length</text>',
    ]
    for score in range(1, 6):
        y = bottom - (score - 1) * plot_height / 4
        parts.extend(
            (
                f'<line x1="{left}" y1="{y:.1f}" x2="{left + plot_width}" y2="{y:.1f}" stroke="#d8dee8"/>',
                f'<text x="{left - 14}" y="{y + 5:.1f}" text-anchor="end" font-family="sans-serif" font-size="13">{score}</text>',
            )
        )
    bar_width = 42
    colors = ("#3274a1", "#e1812c")
    for index, group in enumerate(groups):
        center = left + 110 + index * 205
        for offset, key in ((-bar_width - 3, "judge_average"), (3, "staff_average")):
            value = float(group[key])
            bar_height = (value - 1) * plot_height / 4
            x = center + offset
            y = bottom - bar_height
            parts.extend(
                (
                    f'<rect x="{x}" y="{y:.1f}" width="{bar_width}" height="{bar_height:.1f}" fill="{colors[0 if key == "judge_average" else 1]}"/>',
                    f'<text x="{x + bar_width / 2}" y="{y - 7:.1f}" text-anchor="middle" font-family="sans-serif" font-size="12">{value:.2f}</text>',
                )
            )
        parts.append(
            f'<text x="{center}" y="{bottom + 24}" text-anchor="middle" font-family="sans-serif" font-size="13">{group["length_group"]}</text>'
        )
        parts.append(
            f'<text x="{center}" y="{bottom + 43}" text-anchor="middle" font-family="sans-serif" font-size="12">n={group["n"]}</text>'
        )
    parts.extend(
        (
            '<rect x="245" y="390" width="14" height="14" fill="#3274a1"/>',
            '<text x="265" y="402" font-family="sans-serif" font-size="13">AI judge average</text>',
            '<rect x="420" y="390" width="14" height="14" fill="#e1812c"/>',
            '<text x="440" y="402" font-family="sans-serif" font-size="13">Staff average</text>',
            f'<text transform="translate(24 {top + plot_height / 2}) rotate(-90)" text-anchor="middle" font-family="sans-serif" font-size="14">Average score (1–5)</text>',
            "</svg>",
        )
    )
    return "\n".join(parts)


def build_notebook(summary, system_rows, judge_rows, self_rows):
    system_table = format_table(
        system_rows,
        (
            "system",
            "correct_share",
            "wilson_95_ci",
            "average_human_score",
            "average_seconds",
            "within_2_seconds",
            "monthly_cost_inr",
            "budget_pass",
            "all_thresholds_pass",
        ),
    )
    judge_table = format_table(
        judge_rows,
        (
            "length_group",
            "n",
            "judge_average",
            "staff_average",
            "judge_minus_staff",
            "judge_correct_agreement",
        ),
    )
    self_table = format_table(
        self_rows,
        ("response_id", "my_score", "staff_average", "absolute_score_gap", "my_correct", "staff_majority_correct"),
    )
    prompt = (ROOT / "judge_prompt.md").read_text(encoding="utf-8")
    trial_rows = load_csv("judge_trial_10.csv")
    trial_table = format_table(
        [
            {
                **row,
                "score_gap": f'{abs(int(row["judge_score_1_to_5"]) - float(row["staff_average_score"])):.2f}',
            }
            for row in trial_rows
        ],
        ("response_id", "judge_score_1_to_5", "staff_average_score", "score_gap", "judge_is_correct", "staff_majority_correct"),
    )
    chart = (ROOT / "judge_bias_chart.svg").read_text(encoding="utf-8")

    def markdown_cell(source):
        return {"cell_type": "markdown", "metadata": {}, "source": source.splitlines(keepends=True)}

    def code_cell(source, output=None):
        outputs = []
        if output:
            outputs.append(
                {
                    "output_type": "stream",
                    "name": "stdout",
                    "text": output.splitlines(keepends=True),
                }
            )
        return {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": outputs,
            "source": source.splitlines(keepends=True),
        }

    repository_url = "https://github.com/MuhammadTauseefShah/torodo-internship-GenAI.git"
    code = (
        "from pathlib import Path\n"
        "import subprocess, sys\n"
        "project = Path.cwd()\n"
        "if not (project / 'responses.csv').exists():\n"
        "    target = Path('/content/torodo-internship-GenAI')\n"
        f"    subprocess.run(['git', 'clone', '--depth', '1', '{repository_url}', str(target)], check=True)\n"
        "    project = target / 'torodo-GenAI-task5'\n"
        "subprocess.run([sys.executable, str(project / 'analyze_task6.py')], cwd=project, check=True)\n"
        "print('Analysis refreshed from the bundled CSV inputs.')"
    )
    cells = [
        markdown_cell(
            "# Task 6: LLM Judge Evaluation and Model Choice\n\n"
            "Certificate-level analysis of the supplied 240 answers, 720 staff ratings, AI judge scores, and four system costs. "
            "The 95% ranges below are Wilson intervals for each system's 60 consensus-labeled answers; they are descriptive and not paired significance tests.\n\n"
            "**Method note:** I saw the supplied staff and judge marks before finalizing my own 20 ratings because the files were opened together. "
            "The ratings below are my independent fact-based re-score, but they are not a blind first pass."
        ),
        markdown_cell("## Re-run the analysis\n\nThe next cell runs the standard-library script and recreates the CSV summaries and SVG chart. In Colab, it clones this public repository if the input files are not already in the current folder."),
        code_cell(code, "Analysis refreshed from the bundled CSV inputs.\n"),
        markdown_cell("## My 20 ratings compared with staff\n\n" + self_table),
        markdown_cell(
            f"On these 20 answers, my binary correctness matched the staff majority on "
            f"{summary['self_correctness_agreement']}/{summary['self_n']} answers "
            f"({summary['self_correctness_agreement_share']:.1%}); the mean absolute gap from the staff average score was "
            f"{summary['self_mean_absolute_score_gap']:.2f} points."
        ),
        markdown_cell("## AI judge and answer length\n\n" + judge_table),
        {
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [
                {
                    "output_type": "display_data",
                    "data": {"image/svg+xml": chart.splitlines(keepends=True)},
                    "metadata": {},
                }
            ],
            "source": "from IPython.display import SVG, display\n"
            "display(SVG(filename=str(project / 'judge_bias_chart.svg')))\n".splitlines(keepends=True),
        },
        markdown_cell(
            f"The AI judge's correctness label agreed with the staff majority on "
            f"{summary['judge_correct_agreement']}/{summary['n_answers']} answers "
            f"({summary['judge_correct_agreement_share']:.1%}), below the 90% trust requirement. "
            f"Its mean score was {summary['judge_mean_score']:.2f} against the staff mean of "
            f"{summary['staff_mean_score']:.2f} (bias +{summary['judge_score_bias']:.2f})."
        ),
        markdown_cell("## Four-system decision table\n\n" + system_table),
        markdown_cell("## Reusable judge prompt\n\n" + prompt),
        markdown_cell("## Ten-answer prompt trial\n\n" + trial_table + "\n\n"
            "This trial's marks were generated by the current assistant in this session, not by an independently identified external model. "
            "Treat it as a prompt demonstration rather than an independent benchmark."),
        markdown_cell(
            "## Decision\n\n"
            "Choose system D for a cautious pilot: it is the only setup that meets the stated point-accuracy, lower-confidence-bound, speed, and monthly-budget rules in this sample. "
            "Its interval is still wide, and the 60 shared questions do not establish that D is statistically better than A; D is an operational choice, not a proven universal winner. "
            "The existing automatic judge is not trusted for unattended monitoring because it misses the 90% agreement bar and is markedly lenient on long answers."
        ),
    ]
    notebook = {
        "cells": cells,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "version": sys.version.split()[0]},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    (ROOT / "task6_llm_judge_evaluation.ipynb").write_text(
        json.dumps(notebook, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )


def main():
    responses = load_csv("responses.csv")
    human_ratings = load_csv("human_ratings.csv")
    judge_scores = load_csv("judge_scores.csv")
    costs = {row["system"]: float(row["inr_per_100_answers"]) for row in load_csv("costs.csv")}

    if len(responses) != 240 or len(human_ratings) != 720 or len(judge_scores) != 240:
        raise ValueError("Expected 240 responses, 720 staff ratings, and 240 judge scores.")

    by_id = {}
    for row in human_ratings:
        by_id.setdefault(row["response_id"], []).append(row)
    judge_by_id = {row["response_id"]: row for row in judge_scores}

    rows = []
    for response in responses:
        ratings = by_id[response["response_id"]]
        if len(ratings) != 3:
            raise ValueError(f"{response['response_id']} does not have exactly three staff ratings.")
        staff_average = statistics.mean(int(row["score_1_to_5"]) for row in ratings)
        staff_majority = int(sum(int(row["is_correct"]) for row in ratings) >= 2)
        judge = judge_by_id[response["response_id"]]
        rows.append(
            {
                **response,
                "staff_average": staff_average,
                "staff_majority_correct": staff_majority,
                "judge_score": int(judge["score_1_to_5"]),
                "judge_correct": int(judge["is_correct"]),
            }
        )

    system_rows = []
    for system in SYSTEMS:
        subset = [row for row in rows if row["system"] == system]
        count = len(subset)
        correct_count = sum(row["staff_majority_correct"] for row in subset)
        lower, upper = wilson_interval(correct_count, count)
        average_seconds = statistics.mean(float(row["seconds"]) for row in subset)
        within_2 = sum(float(row["seconds"]) <= 2 for row in subset) / count
        monthly_cost = costs[system] * MONTHLY_QUESTIONS / 100
        correct_share = correct_count / count
        lower_ci_pass = lower > 0.78
        quality_point_pass = correct_share >= 0.85
        speed_pass = within_2 >= 0.50
        budget_pass = monthly_cost <= BUDGET_INR
        system_rows.append(
            {
                "system": system,
                "n": count,
                "correct_count": correct_count,
                "correct_share": f"{correct_share:.1%}",
                "wilson_95_ci": f"{lower:.1%}–{upper:.1%}",
                "ci95_low": f"{lower:.6f}",
                "ci95_high": f"{upper:.6f}",
                "average_human_score": f'{statistics.mean(row["staff_average"] for row in subset):.3f}',
                "average_ai_judge_score": f'{statistics.mean(row["judge_score"] for row in subset):.3f}',
                "average_seconds": f"{average_seconds:.3f}",
                "within_2_seconds": f"{within_2:.1%}",
                "cost_per_100_answers_inr": f"{costs[system]:.2f}",
                "monthly_cost_inr": f"{monthly_cost:.2f}",
                "budget_pass": str(budget_pass).lower(),
                "quality_point_pass": str(quality_point_pass).lower(),
                "lower_ci_pass": str(lower_ci_pass).lower(),
                "speed_pass": str(speed_pass).lower(),
                "all_thresholds_pass": str(
                    budget_pass and quality_point_pass and lower_ci_pass and speed_pass
                ).lower(),
            }
        )
    write_csv("system_comparison.csv", list(system_rows[0]), system_rows)

    length_bins = (
        ("short_<=16_words", lambda words: words <= 16),
        ("mid_17_to_30_words", lambda words: 17 <= words <= 30),
        ("long_>30_words", lambda words: words > 30),
    )
    judge_rows = []
    for label, predicate in length_bins:
        subset = [row for row in rows if predicate(int(row["words"]))]
        if not subset:
            continue
        judge_rows.append(
            {
                "length_group": label,
                "n": len(subset),
                "average_words": f'{statistics.mean(int(row["words"]) for row in subset):.2f}',
                "judge_average": f'{statistics.mean(row["judge_score"] for row in subset):.3f}',
                "staff_average": f'{statistics.mean(row["staff_average"] for row in subset):.3f}',
                "judge_minus_staff": f'{statistics.mean(row["judge_score"] - row["staff_average"] for row in subset):+.3f}',
                "judge_correct_agreement": f'{statistics.mean(row["judge_correct"] == row["staff_majority_correct"] for row in subset):.1%}',
                "judge_correct_rate": f'{statistics.mean(row["judge_correct"] for row in subset):.1%}',
                "staff_majority_correct_rate": f'{statistics.mean(row["staff_majority_correct"] for row in subset):.1%}',
            }
        )
    write_csv("judge_length_summary.csv", list(judge_rows[0]), judge_rows)
    chart_svg = svg_chart(judge_rows)
    (ROOT / "judge_bias_chart.svg").write_text(chart_svg + "\n", encoding="utf-8")

    self_ratings = load_csv("my_20_ratings.csv")
    self_ids = [rating["response_id"] for rating in self_ratings]
    if len(self_ids) != 20 or len(set(self_ids)) != 20:
        raise ValueError("The self-rating file must contain 20 unique answers.")
    if any(int(rating["score_1_to_5"]) not in range(1, 6) for rating in self_ratings):
        raise ValueError("Self-ratings must use scores from 1 to 5.")
    self_rows = []
    for rating in self_ratings:
        matching = next(row for row in rows if row["response_id"] == rating["response_id"])
        self_rows.append(
            {
                "response_id": rating["response_id"],
                "my_score": int(rating["score_1_to_5"]),
                "staff_average": f'{matching["staff_average"]:.2f}',
                "absolute_score_gap": f'{abs(int(rating["score_1_to_5"]) - matching["staff_average"]):.2f}',
                "my_correct": int(rating["is_correct"]),
                "staff_majority_correct": matching["staff_majority_correct"],
                "correctness_match": int(int(rating["is_correct"]) == matching["staff_majority_correct"]),
            }
        )
    write_csv("self_vs_staff.csv", list(self_rows[0]), self_rows)

    judge_correct_agreement = sum(
        row["judge_correct"] == row["staff_majority_correct"] for row in rows
    )
    judge_mean_score = statistics.mean(row["judge_score"] for row in rows)
    staff_mean_score = statistics.mean(row["staff_average"] for row in rows)
    judge_score_bias = judge_mean_score - staff_mean_score
    self_matches = sum(row["correctness_match"] for row in self_rows)
    self_gap = statistics.mean(float(row["absolute_score_gap"]) for row in self_rows)
    trial = load_csv("judge_trial_10.csv")
    if len(trial) != 10 or len({row["response_id"] for row in trial}) != 10:
        raise ValueError("The prompt trial must contain 10 unique answers.")
    rows_by_id = {row["response_id"]: row for row in rows}
    for trial_row in trial:
        matching = rows_by_id[trial_row["response_id"]]
        if not math.isclose(
            float(trial_row["staff_average_score"]),
            matching["staff_average"],
            abs_tol=0.01,
        ):
            raise ValueError(f"Incorrect staff average in prompt trial for {trial_row['response_id']}.")
        if int(trial_row["staff_majority_correct"]) != matching["staff_majority_correct"]:
            raise ValueError(f"Incorrect staff majority in prompt trial for {trial_row['response_id']}.")
        expected_match = int(
            int(trial_row["judge_is_correct"]) == matching["staff_majority_correct"]
        )
        if int(trial_row["match_staff_correctness"]) != expected_match:
            raise ValueError(f"Incorrect trial agreement for {trial_row['response_id']}.")
    trial_score_gap = statistics.mean(
        abs(int(row["judge_score_1_to_5"]) - float(row["staff_average_score"]))
        for row in trial
    )
    trial_correct_matches = sum(int(row["match_staff_correctness"]) for row in trial)
    summary = {
        "n_answers": len(rows),
        "judge_correct_agreement": judge_correct_agreement,
        "judge_correct_agreement_share": judge_correct_agreement / len(rows),
        "judge_mean_score": judge_mean_score,
        "staff_mean_score": staff_mean_score,
        "judge_score_bias": judge_score_bias,
        "all_correct_baseline_agreement": statistics.mean(
            row["staff_majority_correct"] for row in rows
        ),
        "self_n": len(self_rows),
        "self_correctness_agreement": self_matches,
        "self_correctness_agreement_share": self_matches / len(self_rows),
        "self_mean_absolute_score_gap": self_gap,
        "trial_n": len(trial),
        "trial_correct_matches": trial_correct_matches,
        "trial_correct_agreement_share": trial_correct_matches / len(trial),
        "trial_mean_absolute_score_gap": trial_score_gap,
    }
    (ROOT / "analysis_summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )

    displayed_system_fields = (
        "system",
        "correct_share",
        "wilson_95_ci",
        "average_human_score",
        "average_seconds",
        "within_2_seconds",
        "monthly_cost_inr",
        "budget_pass",
        "all_thresholds_pass",
    )
    displayed_judge_fields = (
        "length_group",
        "n",
        "judge_average",
        "staff_average",
        "judge_minus_staff",
        "judge_correct_agreement",
    )
    print("System comparison")
    print(format_table(system_rows, displayed_system_fields))
    print("\nJudge by answer length")
    print(format_table(judge_rows, displayed_judge_fields))
    print(
        f"\nAI judge correctness agreement: {judge_correct_agreement}/{len(rows)} "
        f"({judge_correct_agreement / len(rows):.1%}); mean score bias "
        f"{judge_score_bias:+.3f}."
    )
    print(
        f"Self vs staff: {self_matches}/{len(self_rows)} correctness matches; "
        f"mean absolute score gap {self_gap:.3f}."
    )
    print(
        f"Ten-answer prompt trial: {trial_correct_matches}/{len(trial)} correctness "
        f"matches; mean absolute score gap {trial_score_gap:.3f}. "
        "This is not an independent external-model benchmark."
    )
    build_notebook(summary, system_rows, judge_rows, self_rows)


if __name__ == "__main__":
    main()
