"""Extra experiment for Task 2 (e.g. n=4 model)."""
import os
import random
from pathlib import Path
from tinygen.ngram import NGramModel, clean_corpus, generate

def main():
    os.makedirs("results/extra", exist_ok=True)
    root = Path(__file__).resolve().parent
    raw = (root / "data" / "announcements_train.txt").read_text(encoding="utf-8").splitlines()
    lines = clean_corpus(raw)
    
    m = NGramModel(n=4, k=0.01).fit(lines)
    perp = m.perplexity(lines[:200])
    print(f"n=4 k=0.01 train subset perplexity: {perp:.3f}")
    
    rng = random.Random(42)
    samples = [generate(m, rng, strategy="sample", temperature=1.0) for _ in range(50)]
    
    with open("results/extra/n4_samples.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(samples) + "\n")
    print("Extra experiment completed and saved to results/extra/n4_samples.txt")

if __name__ == "__main__":
    main()
