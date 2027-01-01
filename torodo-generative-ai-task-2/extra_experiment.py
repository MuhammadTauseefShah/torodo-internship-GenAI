"""Extra experiment for Task 2: testing n=4 n-gram model with k=0.01."""
import csv
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from tinygen.fact_check import check_announcement, load_facts
from tinygen.metrics import copy_rate, distinct_n
from tinygen.ngram import NGramModel, clean_corpus, generate, normalise_line

def read_lines(path):
    return path.read_text(encoding="utf-8").splitlines()

def main():
    out = ROOT / "results" / "extra"
    out.mkdir(parents=True, exist_ok=True)

    raw = read_lines(ROOT / "data" / "announcements_train.txt")
    train = clean_corpus(raw)
    heldout = [normalise_line(x) for x in read_lines(ROOT / "data" / "announcements_heldout.txt") if x.strip()]

    # Extra model: n=4, k=0.01
    model = NGramModel(n=4, k=0.01).fit(train)
    ppl = model.perplexity(heldout)

    facts = load_facts(ROOT / "data" / "timetable_facts.csv")
    train_set = set(train)
    rng = random.Random(2027)
    n_samples = 200
    lines = [generate(model, rng, strategy="sample", temperature=1.0) for _ in range(n_samples)]
    
    (out / "samples_n4.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")

    verdicts = [check_announcement(x, facts) for x in lines]
    v, i, nc = (verdicts.count(c) for c in ("valid", "impossible", "no_claim"))
    hall = i / (v + i) if (v + i) else 0.0
    c_rate = copy_rate(lines, train_set)
    d2 = distinct_n(lines, 2)

    summary = {
        "n": 4,
        "k": 0.01,
        "heldout_perplexity": round(ppl, 3),
        "vocab_size": len(model.vocab),
        "distinct_2": round(d2, 4),
        "copy_rate": round(c_rate, 4),
        "valid": v,
        "impossible": i,
        "no_claim": nc,
        "hallucination_rate": round(hall, 4)
    }

    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print("Extra experiment summary:", summary)

if __name__ == "__main__":
    main()
