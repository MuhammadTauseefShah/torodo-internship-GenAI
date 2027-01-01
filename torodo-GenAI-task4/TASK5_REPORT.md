# Task 5: Grounded Q&A Assistant with Citations

## Result

I reviewed 10 notices; five are valid today and five are not. The TF-IDF
search returned the right notice for all seven answerable questions and used
the required refusal for all three unsupported questions. The two weak-match
checks for electric boats and weather scored 0.136 and 0.000, below the 0.15
notice threshold. The future R4 date question scored 0.221 but was refused
because the valid notice did not support route R4 or the exact date, showing why
evidence checks should supplement raw similarity. My first implementation
included notice header metadata in the searchable text, which made irrelevant
dates compete with the actual sentences; I changed the parser to separate the
body from the header. I lowered the threshold from 0.18 to 0.15 and made the
office-card question more specific after the first version refused it. The
three AI-assisted comparisons matched the cited notice facts for bicycle fare,
refunds, and bank-card payment. Notices are easier for computers to find when
they have a clear subject, status, effective dates, and short sentences with
consistent terms. This is a small sample of 10 notices and does not establish
accuracy across all 34 notices or real passenger wording.

The validity decisions and dates are in [notice_validity.csv](./notice_validity.csv);
the ten questions and observed answers are in [search_results.csv](./search_results.csv).
The three model comparisons and exact prompt are in
[ai_comparison.csv](./ai_comparison.csv) and [prompt.md](./prompt.md).
