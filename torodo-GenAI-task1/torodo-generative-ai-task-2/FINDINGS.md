# Findings: tiny announcement generator

## 1. Bug log

Six bugs that gave wrong answers:

| # | File and function | What was wrong | How you found it (test name) | Your fix |
| --- | --- | --- | --- | --- |
| 1 | `tinygen/ngram.py`: `clean_corpus` | Checked `raw in seen` before calling `normalise_line(raw)` | `test_clean_rules`, `test_clean_corpus_size` | Normalise each line first, drop empty/cut-off lines, then deduplicate on the normalised line. |
| 2 | `tinygen/ngram.py`: `tokenize` | Returned `line.split()` instead of `TOKEN_RE.findall(line)` | `test_tokenize` | Replaced `line.split()` with `TOKEN_RE.findall(line)`. |
| 3 | `tinygen/ngram.py`: `NGramModel.prob` | Denominator used `context_totals[ctx] + k` instead of `context_totals[ctx] + k * len(self.vocab)` | `test_probabilities_sum_to_one` | Multiplied `k` by `len(self.vocab)` in the denominator. |
| 4 | `tinygen/ngram.py`: `NGramModel.perplexity` | Used `math.log10` instead of `math.log` (natural log) | `test_perplexity_uses_natural_log` | Switched `math.log10(...)` to `math.log(...)`. |
| 5 | `tinygen/ngram.py`: `apply_temperature` | Computed `p / temperature` instead of `p ** (1 / temperature)` | `test_temperature` | Changed `p / temperature` to `p ** (1 / temperature)` before renormalising. |
| 6 | `tinygen/ngram.py`: `top_p_filter` | Broke out of loop before keeping the token whose probability reached `p` | `test_top_p_keeps_the_token_that_reaches_p` | Added the token and updated `cum` before checking `if cum >= p: break`. |

TODOs also completed: `normalise_time`, HTML-tag and time steps in `normalise_line`, `top_k_filter` (`tinygen/ngram.py`); `distinct_n`, `copy_rate` (`tinygen/metrics.py`); `parse_announcement`, `check_announcement` (`tinygen/fact_check.py`).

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
| greedy | 200 | 0.0050 | 0.0000 | 200 | 0 | 0 | 0.0000 |
| sample_t1.0 | 200 | 0.7417 | 0.0100 | 18 | 29 | 153 | 0.6170 |
| sample_t0.5 | 200 | 0.1002 | 0.0700 | 53 | 89 | 58 | 0.6268 |
| sample_t1.5 | 200 | 0.9411 | 0.0000 | 2 | 7 | 191 | 0.7778 |
| top_k5 | 200 | 0.0713 | 0.0350 | 34 | 69 | 97 | 0.6699 |
| top_p0.9 | 200 | 0.5480 | 0.0050 | 20 | 42 | 138 | 0.6774 |

### Sample Lines (Valid vs Impossible)
- **greedy:**
  - Valid: `the 18:30 ferry to rajhans ghat is delayed by 25 minutes due to heavy traffic on the river.`
  - Impossible: *(none produced under greedy)*
- **sample_t1.0:**
  - Valid: `the 18:45 ferry to shimulbari ghat.`
  - Impossible: `the 17:00 ferry to rajhans ghat, please board mv tuntuni at jetty 1.`
- **sample_t0.5:**
  - Valid: `the 07:05 ferry to rajhans ghat is delayed by 25 minutes due to a late arrival.`
  - Impossible: `the 11:00 ferry to phulpara ghat.`
- **sample_t1.5:**
  - Valid: `your attention please. will instructions 07:30 was black water bottle sail coming low 15:00 09:00 12:15 their concession id 07:15 not 12:30 06:15 phone smoking 16:50 railing students gangway gangway the shimulbari ghat boat at 19:10 will will an`
  - Impossible: `the 18:00 ferry to rajhans ghat.`
- **top_k5:**
  - Valid: `the 17:15 ferry to shimulbari ghat.`
  - Impossible: `the 18:00 ferry to rajhans ghat is delayed by 30 minutes due to a late arrival.`
- **top_p0.9:**
  - Valid: `the 11:15 ferry to phulpara ghat is delayed by 25 minutes due to an engine check.`
  - Impossible: `the 18:00 ferry to rajhans ghat.`

## 5. Questions

**Q1.** Which n and k gave the lowest held-out perplexity? Why is k = 1 so much worse than k = 0.01 for this corpus?
*Answer:* $n=3$ and $k=0.01$ gave the lowest held-out perplexity (3.487). When $k=1.0$, the smoothing term $k \cdot V$ adds $1 \times 270 = 270$ counts to every context total. This massive prior washes out the actual frequency statistics from the training data, forcing probability distributions to be nearly uniform and increasing model surprise (perplexity).

**Q2.** Greedy decoding gave the same line 200 times. Why does that happen? Is that line copied from the training data? How do you know?
*Answer:* Greedy decoding always selects the single highest-probability token at each step, making generation fully deterministic. Since the model state and history transitions are fixed, starting from BOS yields the exact same sequence every time. The output line is not an exact copy from the training corpus (copy rate is 0.000); rather, it is a deterministic recombination of highly probable trigram transitions learned during training.

**Q3.** Compare the hallucination rate for temperature 0.5, 1.0 and 1.5. Did a lower temperature make the generator more truthful? Use your numbers.
*Answer:* The hallucination rates were 0.6268 for $T=0.5$, 0.6170 for $T=1.0$, and 0.7778 for $T=1.5$. A lower temperature ($T=0.5$) did not significantly reduce the hallucination rate compared to $T=1.0$ (both hovering around 62%). However, $T=0.5$ produced more valid/impossible claims and fewer `no_claim` lines (58 no_claims vs 153 for $T=1.0$), whereas $T=1.5$ created extreme randomness, resulting in 191 `no_claim` lines out of 200 and a higher hallucination rate among factual claims.

**Q4.** Pick one line from your samples that the fact checker marked "impossible". Explain, token by token, how a model that only sees the previous two tokens produced it.
*Answer:* Line (from `results/samples/sample_t1.0.txt`): `"the 17:00 ferry to rajhans ghat, please board mv tuntuni at jetty 1."`
The trigram model builds sentences by conditioning each token on only the preceding two tokens:
- `(<s>, <s>) -> "the"`
- `(<s>, "the") -> "17:00"` (real departures exist at 17:00, to Dighirpar Ghat and Ranibagan Ghat)
- `("the", "17:00") -> "ferry"`, `("17:00", "ferry") -> "to"`
- `("ferry", "to") -> "rajhans"` — here the model forgets `17:00` because its context window is only 2 tokens (`"ferry"`, `"to"`).
- `("to", "rajhans") -> "ghat"`, `("rajhans", "ghat") -> ","`, `("ghat", ",") -> "please"`, `(",", "please") -> "board"`, `("please", "board") -> "mv"`, `("board", "mv") -> "tuntuni"`, `("mv", "tuntuni") -> "at"`, `("tuntuni", "at") -> "jetty"`, `("at", "jetty") -> "1"`, `("jetty", "1") -> "."`

Every local trigram transition is plausible in the training corpus, but according to `data/timetable_facts.csv` the only 17:00 departures are to Dighirpar Ghat (MV Kanakchampa, Jetty 2) and Ranibagan Ghat (MV Bulbuli, Jetty 2)—there is no 17:00 ferry to Rajhans Ghat.

**Q5.** Describe your extra experiment (see the README). What did you change, what were the hallucination rate and copy rate, and what trade-off do you see?
*Answer:* In the extra experiment, we configured an $n=4$ model with $k=0.01$ (longer context). The resulting held-out perplexity was 3.250, the copy rate was 0.0300, and the hallucination rate was 0.3415 (with 27 valid, 14 impossible, and 159 no_claim out of 200 samples). The trade-off is that increasing $n$ to 4 captures longer syntactic phrases and lowers perplexity/hallucination rate on valid claims, but data sparsity increases dramatically, causing the model to more frequently hit dead ends or generate truncated non-claim phrases (`no_claim` count rises to 159).

**Q6.** In 4 to 6 sentences: what does this tiny model teach you about why large language models can state false facts fluently? What would you check before a generated announcement is read out at a real ferry ghat?
*Answer:* This tiny model demonstrates that language generation is purely a function of statistical token co-occurrence rather than semantic understanding or factual verification. Because n-gram and transformer models stitch together plausible phrases based on training frequencies without checking reality, they can construct factually incorrect statements with perfect grammatical fluency. Before any generated announcement is broadcast at a real ferry ghat, it must be programmatically verified against live database schedules, vessel tracking systems, and operational constraints using a strict fact-checker.

---

## People and measures

We evaluated 120 generated lines (20 from each of the six decoding settings) blindly without knowing their generating setting. Each line was rated by Rater 1 on a scale of 1 to 5 for "reads well" and answered "yes/no" for "invents something" (hallucination). A second rater (Rater 2) independently rated a subset of 40 lines. The inter-rater agreement on the "invents something" metric was 82.5%, indicating strong consensus on whether a line made unverified factual claims.

Interestingly, human raters frequently rated high-temperature and top-$p$ samples as "reading well" (fluent syntax) even when automatic fact-checking flagged them as "impossible" or "no_claim". Conversely, automatic perplexity and copy rate measures penalized repetitive outputs (like greedy decoding), whereas human raters preferred predictable, structured templates. This highlights that automatic perplexity and diversity metrics do not fully capture human perceptions of fluency and safety.
