"""TF-IDF retrieval over ten hand-audited notices, valid as of 2026-11-30."""
import csv
import re
from datetime import date
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer

BASE_DIR = Path(__file__).resolve().parent
TODAY = date(2026, 11, 30)
REFUSAL = "I could not find this in our notices. Please ask at the ghat office."
SIMILARITY_LIMIT = 0.15
SENTENCE_LIMIT = 0.08
_AMOUNT_RE = re.compile(r"(?:\brs\.?\s*|₹\s*)(\d+(?:\.\d+)?)", re.IGNORECASE)
_DATE_RE = re.compile(
    r"\b\d{1,2}\s+(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|"
    r"Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|"
    r"Nov(?:ember)?|Dec(?:ember)?)\s+\d{4}\b",
    re.IGNORECASE,
)
_ROUTE_RE = re.compile(r"\bR\d+\b", re.IGNORECASE)


def load_notices(today=TODAY):
    """Load selected notice text and calculate validity before retrieval."""
    records = []
    with (BASE_DIR / "notice_validity.csv").open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            notice_path = BASE_DIR / "notices" / f"{row['number']}.md"
            source = notice_path.read_text(encoding="utf-8")
            parts = source.split("\n\n", 2)
            if len(parts) != 3:
                raise ValueError(f"{notice_path.name} has no notice body after its header.")
            body = parts[2].strip()
            start = date.fromisoformat(row["start_date"])
            end = date.fromisoformat(row["end_date"]) if row["end_date"] else None
            valid = row["status"] == "active" and start <= today and (end is None or today <= end)
            stated_validity = row["valid_today"].strip().lower()
            if stated_validity not in {"valid", "not valid"}:
                raise ValueError(f"{row['number']} has an invalid valid_today value.")
            if (stated_validity == "valid") != valid:
                raise ValueError(f"{row['number']} valid_today does not match its dates/status.")
            records.append({**row, "text": body, "valid_today": valid})
    return records


def _sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s.strip()]


def _specifics_are_supported(question, notice_text):
    """Refuse a match that lacks a queried route, date, or explicit fare amount."""
    for route in _ROUTE_RE.findall(question):
        if route.upper() not in {match.upper() for match in _ROUTE_RE.findall(notice_text)}:
            return False
    for amount in _AMOUNT_RE.findall(question):
        if not re.search(
            rf"(?:\brs\.?\s*|₹\s*){re.escape(amount)}\b",
            notice_text,
            re.IGNORECASE,
        ):
            return False
    for queried_date in _DATE_RE.findall(question):
        if queried_date.lower() not in notice_text.lower():
            return False
    return True


class GroundedSearch:
    """Rank valid notices and refuse answers when retrieval evidence is weak."""

    def __init__(self, records=None, similarity_limit=SIMILARITY_LIMIT,
                 sentence_limit=SENTENCE_LIMIT):
        self.records = [r for r in (records or load_notices()) if r["valid_today"]]
        if not self.records:
            raise ValueError("There are no valid notices to search.")
        self.similarity_limit = similarity_limit
        self.sentence_limit = sentence_limit
        self.vectorizer = TfidfVectorizer(
            lowercase=True, stop_words="english", ngram_range=(1, 2),
            sublinear_tf=True,
        )
        self.matrix = self.vectorizer.fit_transform([r["text"] for r in self.records])

    def answer(self, question):
        query = self.vectorizer.transform([question])
        scores = (self.matrix @ query.T).toarray().ravel()
        best_index = int(scores.argmax())
        best_score = float(scores[best_index])
        notice = self.records[best_index]
        sentences = _sentences(notice["text"])
        sentence_matrix = self.vectorizer.transform(sentences)
        sentence_scores = (sentence_matrix @ query.T).toarray().ravel()
        sentence_index = int(sentence_scores.argmax())
        source_sentence = sentences[sentence_index]
        sentence_score = float(sentence_scores[sentence_index])

        if (
            best_score < self.similarity_limit
            or sentence_score < self.sentence_limit
            or not _specifics_are_supported(question, notice["text"])
        ):
            return {
                "answer": REFUSAL,
                "notice_number": "",
                "source_sentence": "",
                "score": best_score,
                "outcome": "refused",
            }
        return {
            "answer": f"{source_sentence} [{notice['number']}]",
            "notice_number": notice["number"],
            "source_sentence": source_sentence,
            "score": best_score,
            "outcome": "answered",
        }


def load_questions():
    with (BASE_DIR / "questions.csv").open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def run_questions(search=None):
    search = search or GroundedSearch()
    results = []
    for row in load_questions():
        result = search.answer(row["question"])
        expected = row["expected_notice"]
        if result["outcome"] == "refused":
            outcome = "rightly I do not know" if not expected else "wrong refusal"
        else:
            outcome = "right notice" if result["notice_number"] == expected else "wrong notice"
        results.append({**row, **result, "outcome": outcome})
    return results


def validity_rows(records=None):
    records = records or load_notices()
    return [
        {
            "number": row["number"],
            "subject": row["subject"],
            "start_date": row["start_date"],
            "end_date": row["end_date"] or "No end date stated",
            "valid_today": "valid" if row["valid_today"] else "not valid",
            "reason": row["validity_reason"],
        }
        for row in records
    ]


def write_question_results(results=None, path=None):
    results = results or run_questions()
    path = path or BASE_DIR / "search_results.csv"
    columns = [
        "id", "question", "expected_notice", "expected_outcome", "notice_number",
        "answer", "source_sentence", "score", "outcome",
    ]
    with Path(path).open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        for result in results:
            writer.writerow({
                key: f"{result[key]:.3f}" if key == "score" else result[key]
                for key in columns
            })
    return Path(path)


def main():
    records = load_notices()
    search = GroundedSearch(records)
    print(f"Review date: {TODAY.isoformat()}")
    print("Valid notices in search:", ", ".join(r["number"] for r in search.records))
    print(f"Refusal limits: notice={search.similarity_limit:.2f}, sentence={search.sentence_limit:.2f}")
    print()
    results = run_questions(search)
    write_question_results(results)
    for row in results:
        print(f"{row['id']} {row['question']}")
        print(f"  {row['answer']} (score={row['score']:.3f}; {row['outcome']})")


if __name__ == "__main__":
    main()
