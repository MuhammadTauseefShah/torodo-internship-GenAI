# Execution Plan: Task 2 - N-Gram Text Generator and Evaluation

This execution plan outlines the steps required to complete Task 2 of the Generative AI internship (both core foundation requirements and full version implementation & experiments).

## Phase 1: Planning & Conceptual Foundation (`planning.md`)
- Create this execution plan in `planning.md`.
- Review and explain core concepts:
  1. Corpus Cleaning & Normalisation (HTML tags, time formats, whitespace).
  2. Tokenisation (splitting words and punctuation).
  3. N-gram Language Models & Add-$k$ Smoothing (probability estimation, handling unseen n-grams, role of $k \cdot V$).
  4. Perplexity (measuring model fit on held-out text using natural log).
  5. Decoding Strategies (Greedy, Temperature scaling, Top-$k$ filtering, Top-$p$ / nucleus filtering).
  6. Evaluation Metrics (`distinct_n` for diversity, `copy_rate` for corpus copying).
  7. Fact-Checking / Hallucination Detection (parsing announcements against `timetable_facts.csv`).

## Phase 2: Implementation & Bug Fixing (Passing all 25 Tests)
1. **Corpus Cleaning & Normalisation (`tinygen/ngram.py`)**:
   - Fix `normalise_time` (converting various time formats like "7:40 PM" to "19:40").
   - Fix HTML entity/tag rules and whitespace handling in `normalise_line`.
   - Fix `clean_corpus` (filtering out duplicates/empty lines correctly to match `EXPECTED_CLEAN_LINES` = 1,058).
2. **Tokenisation (`tinygen/ngram.py`)**:
   - Fix `tokenize` so punctuation like periods (`.`) are separated properly from tokens (e.g. `"1."` -> `["1", "."]`).
3. **NGramModel (`tinygen/ngram.py`)**:
   - Fix smoothing probability calculations (ensuring probabilities sum to 1 and $k \cdot V$ denominator is correct).
   - Fix perplexity calculation using natural log.
4. **Decoding (`tinygen/ngram.py`)**:
   - Fix `apply_temperature`.
   - Implement `top_k_filter`.
   - Fix `top_p_filter`.
5. **Evaluation Metrics (`tinygen/metrics.py`)**:
   - Implement `distinct_n` (calculating distinct n-grams across lines).
   - Implement `copy_rate` (calculating fraction of generated lines matching training data).
6. **Fact Checking (`tinygen/fact_check.py`)**:
   - Implement `parse_announcement` (extracting time, Ghat, vessel, jetty, type).
   - Implement `check_announcement` (verifying against timetable facts: valid, wrong_destination, wrong_jetty_or_vessel, ghat_before_boat, no_claim, impossible).

## Phase 3: Verification & Experiments
1. Run `python3 -m unittest -v` to ensure all 25 tests pass successfully.
2. Run `python3 run_experiments.py` to generate results (`results/clean_stats.json`, `results/perplexity.csv`, `results/generation_metrics.csv`, and `results/samples/`).
3. Implement `extra_experiment.py` (e.g., $n=4$ or smaller $k$) and save output in `results/extra/`.
4. Create `FINDINGS.md` based on `FINDINGS_TEMPLATE.md` with the bug log, tables, and answers to Q1–Q6.
5. Create `results/human_ratings.csv` and add the "People and measures" section in `FINDINGS.md`.
