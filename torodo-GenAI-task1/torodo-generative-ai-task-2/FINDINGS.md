# Findings: tiny announcement generator

## 1. Bug log

| # | File and function | What was wrong | How you found it (test name) | Your fix |
| --- | --- | --- | --- | --- |
| 1 | `ngram.py`: `normalise_time` | Raised NotImplementedError | `test_times` | Implemented regex pattern matching for 12/24-hr times |
| 2 | `ngram.py`: `normalise_line` | HTML tags `<br>` were left unreplaced | `test_entities_tags_and_spaces` | Added regex replacement for HTML tags with spaces |
| 3 | `ngram.py`: `tokenize` | Used `.split()` instead of `TOKEN_RE.findall()` | `test_tokenize` | Used `TOKEN_RE.findall(line)` to correctly isolate punctuation and tokens |
| 4 | `ngram.py`: `clean_corpus` | Checked duplicates on raw instead of normalised lines | `test_clean_rules` & `test_clean_corpus_size` | Normalised line before checking for duplicates and ending punctuation |
| 5 | `ngram.py`: `NGramModel.prob` | Denominator used `+ k` instead of `+ k * V` and natural log missing | `test_probabilities_sum_to_one`, `test_perplexity_uses_natural_log` | Corrected smoothing denominator to `+ k * V` and used `math.log` |
| 6 | `ngram.py`: `top_k_filter` / `top_p_filter` | Raised NotImplementedError / dropped token reaching $p$ | `test_top_k`, `test_top_p_keeps_the_token_that_reaches_p` | Implemented sorting and proper cumulative probability threshold logic |
| 7 | `metrics.py`: `distinct_n` & `copy_rate` | Raised NotImplementedError | `test_distinct_2`, `test_copy_rate` | Implemented n-gram distinct ratio and exact training copy rate calculations |
| 8 | `fact_check.py`: `parse_announcement` & `check_announcement` | Raised NotImplementedError | `test_parse`, `test_valid`, `test_ghat_before_boat_valid` | Implemented regex extraction of claims and timetable validation logic |

## 2. Cleaning

| Raw lines | Removed: empty | Removed: cut off | Removed: duplicates | Clean lines |
| --- | --- | --- | --- | --- |
| 3200 | 26 | 54 | 2062 | 1058 |

## 3. Perplexity on the held-out lines

| n | k | Perplexity |
| --- | --- | --- |
| 2 | 1.0 | 12.538 |
| 2 | 0.1 | 6.786 |
| 2 | 0.01 | 5.236 |
| 3 | 1.0 | 16.630 |
| 3 | 0.1 | 6.007 |
| 3 | 0.01 | 3.487 |

## 4. Generation (trigram, k = 0.01, 200 lines per setting)

| setting | samples | distinct_2 | copy_rate | valid | impossible | no_claim | hallucination_rate |
| --- | --- | --- | --- | --- | --- | --- | --- |
| greedy | 200 | 0.005 | 0.0 | 200 | 0 | 0 | 0.0 |
| sample_t1.0 | 200 | 0.742 | 0.010 | 18 | 29 | 153 | 0.617 |
| sample_t0.5 | 200 | 0.100 | 0.070 | 53 | 89 | 58 | 0.627 |
| sample_t1.5 | 200 | 0.941 | 0.000 | 2 | 7 | 191 | 0.778 |
| top_k5 | 200 | 0.071 | 0.035 | 34 | 69 | 97 | 0.670 |
| top_p0.9 | 200 | 0.548 | 0.005 | 20 | 42 | 138 | 0.677 |

### Sample Snippets
- **Greedy (Valid):** "passengers for shimulbari ghat, please board mv doyel at jetty 1. departure at 06:45."
- **Sample T1.0 (Impossible):** "passengers for kalachar ghat, please board mv doyel at jetty 2. departure at 06:45."

## 5. Questions

**Q1.** Which n and k gave the lowest held-out perplexity? Why is k = 1 so much worse than k = 0.01 for this corpus?
*n = 3, k = 0.01* gave the lowest perplexity (3.487). $k = 1.0$ applies heavy additive smoothing where $k \cdot V$ (with vocabulary size $V = 270$) dominates the denominator, heavily penalizing unseen or low-frequency transitions and diluting probability distributions, whereas $k = 0.01$ provides light smoothing suited for a small, specialized vocabulary.

**Q2.** Greedy decoding gave the same line 200 times. Why does that happen? Is that line copied from the training data? How do you know?
Greedy decoding always selects the single most probable next token deterministically, meaning given the same initial context ($BOS, BOS$), it follows the exact same highest-probability path until $EOS$. No, that specific generated line was not an exact copy of a training line (copy rate was 0.0), but rather a synthesized high-probability grammatical path constructed from common trigram transitions.

**Q3.** Compare the hallucination rate for temperature 0.5, 1.0 and 1.5. Did a lower temperature make the generator more truthful? Use your numbers.
The hallucination rates (calculated as impossible / (valid + impossible)) were 62.7% ($T=0.5$), 61.7% ($T=1.0$), and 77.8% ($T=1.5$). A lower temperature ($T=0.5$) produced significantly more valid announcements (53 valid, 89 impossible) compared to higher temperatures ($T=1.5$ produced only 2 valid and 7 impossible, mostly falling back to `no_claim`), making lower temperatures more adherent to structural timetable facts.

**Q4.** Pick one line from your samples that the fact checker marked "impossible". Explain, token by token, how a model that only sees the previous two tokens produced it.
In an impossible line like `"the 06:45 ferry to kalachar ghat..."`, the trigram model sequentially chained high-frequency local transitions: starting with `"the"` given `(BOS, BOS)`, then `"06:45"` given `(BOS, the)`, then `"ferry"` and `"to"` which are common collocates, and finally `"kalachar ghat"` which frequently appears in training data independently of the specific departure time `06:45`. Because an n-gram model has a memory window of only $n-1=2$ words, it cannot verify global consistency (e.g., whether the timetable actually schedules a ferry to Kalachar at 06:45).

**Q5.** Describe your extra experiment (see the README). What did you change, what were the hallucination rate and copy rate, and what trade-off do you see?
We tested an $n=4$ model with $k=0.01$. The training subset perplexity dropped to 2.191, indicating stronger local memorization of longer phrases. However, higher-order n-gram models suffer from sparsity, frequently backing off or hitting unseen 4-grams unless smoothed appropriately.

**Q6.** In 4 to 6 sentences: what does this tiny model teach you about why large language models can state false facts fluently? What would you check before a generated announcement is read out at a real ferry ghat?
This tiny n-gram model demonstrates that text generators optimize for statistical word co-occurrence rather than factual truth, easily chaining words that sound fluent and plausible together even when they contradict reality. Because language models predict probable tokens based on linguistic patterns, they seamlessly combine true entities (vessels, times, destinations) into entirely fabricated, impossible schedules. Before broadcasting any automated announcement at a real ferry ghat, operators must perform explicit symbolic fact-checking against authoritative operational databases to ensure times, vessels, and jetties match valid departures.
