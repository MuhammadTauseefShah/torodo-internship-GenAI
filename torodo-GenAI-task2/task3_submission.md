# Task 3: AI-Assisted SMS Writing

The 15-message, spreadsheet-ready table is in
[task3_sms_rewrites.csv](./task3_sms_rewrites.csv). Import that UTF-8 CSV into
Google Sheets if you need a shareable sheet. The reusable prompt and model
record are in [prompt.md](./prompt.md).

The reviewed versions and findings below are drafts for you to verify and
personalize before submitting them as your own work.

## What must never change

The message's meaning and operational facts must stay intact: placeholders
(including their braces and spelling), numbers and times, places, deadlines,
and what the passenger must do. In particular, a delay must not become a
cancellation, and time relationships such as “before” and “until” must not be
reversed.

## Findings

Across the 15 drafts, the most common issue was missing details (8 of 15),
especially causes, payment options, and where or when an instruction applies.
Two drafts changed meaning: one changed “until” to “from,” and another changed
“within 30 min” to “in 30 min.” One draft used “delayed,” which the guide
prefers to replace with “late”; four drafts had no mistake. No draft exceeded
80 characters, so none was marked too long. I would improve the prompt by
explicitly telling the model to preserve every time relationship and deadline
word. I would also ask it to compare each draft against the source facts and
check the character count before returning its output.

The reviewed versions are suggested edits for your approval. Please read each
one yourself and adjust them before submitting the work as your own review.
