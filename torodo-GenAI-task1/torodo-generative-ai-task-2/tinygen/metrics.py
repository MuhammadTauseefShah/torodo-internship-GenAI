"""Simple measures of generated text."""
from .ngram import tokenize


def distinct_n(lines, n=2):
    """Share of n-grams that are unique, across all lines together.

    Tokenise each line with tokenize(). Count every n-gram of n consecutive
    tokens inside a line (do not join lines). Return
    (number of different n-grams) / (total number of n-grams), or 0.0 if
    there are no n-grams at all.
    Example: ["a b c .", "a b d ."] has 6 bigrams, 5 of them different -> 5/6.
    """
    total = 0
    unique_set = set()
    for line in lines:
        toks = tokenize(line)
        if len(toks) < n:
            continue
        for i in range(len(toks) - n + 1):
            ngram = tuple(toks[i:i + n])
            total += 1
            unique_set.add(ngram)
    if total == 0:
        return 0.0
    return len(unique_set) / total


def copy_rate(generated, training_lines):
    """Share of generated lines that are exactly equal to a training line.

    Return 0.0 for an empty list.
    """
    if not generated:
        return 0.0
    train_set = set(training_lines)
    matches = sum(1 for line in generated if line in train_set)
    return matches / len(generated)
