# Task 4: Safe Tool-Using AI Agent

## Why the yes check matters

Looking up seats is read-only, but holding seats changes availability for other
passengers. Requiring a clear yes protects the passenger from an accidental
booking and makes the assistant responsible for getting consent before it acts.

## What I built

`assistant/certificate_agent.py` has a small in-memory trip dictionary,
`find_seats(route)`, `hold_seat(route, seats)`, a confirmation classifier, and a
chat loop. A hold request only looks up availability and creates a pending
request. `hold_seat` is called by the chat code only after the passenger gives a
clear yes. A no clears the pending request; an unclear answer repeats the
question without changing inventory.

Run the demo and checks from this folder:

```bash
python -m assistant.certificate_agent
python run_ten_chats.py
python -m unittest -v tests.test_certificate_agent
```

## Model, tools, and confirmation

I did not connect a real language model for this certificate-level demo. The
current demo uses a small deterministic parser; the diagram shows how a model
could select a tool while the Python code keeps control of booking.

```text
Passenger message
        |
        v
Language model (planned; returns an intent and route/seats)
        |
        v
Agent validates request -----> find_seats(route) [read-only]
        |                               |
        |                               v
        |                    availability returned to model
        |                               |
        |                       "Shall I hold them?"
        |                               |
        +<---------------- Passenger reply
                        |
                        v
             classify_confirmation(reply)
                 /        |        \
               no      unclear      yes
               |          |          |
          clear pending  ask again   hold_seat(route, seats)
                                      [only from agent code]
```

If a model is connected later, it will not receive a direct booking tool that
can bypass the agent's confirmation check. The model may suggest a lookup or
hold request, but the Python agent must validate it and wait for a clear yes
before calling `hold_seat`.

## API-key safety

No API key was used in this offline demo. If I later connect a hosted model, I
will keep its key outside the repository in an environment variable or secret
manager and read it at runtime.

## Ten test chats

The expected behaviour was written before running `python run_ten_chats.py`.
Every observed outcome below matched the expected result; the automated script
and tests are included in this folder.

| # | Chat | Expected | What happened |
| --- | --- | --- | --- |
| 1 | User: “Please hold 2 seats on R1.” Assistant asks. User: “Yes please.” | Hold exactly two seats after yes. | Held 2; 1 seat remained. **Pass.** |
| 2 | User: “Hold 1 seat on R1.” Assistant asks. User: “No, cancel that.” | Do not hold seats. | Replied “No seats were held.” **Pass.** |
| 3 | User: “Hold 1 seat on R3.” Assistant asks. User: “Maybe.” | Ask again; do not hold until clear yes. | Repeated the question; held 1 only after “Yes please.” **Pass.** |
| 4 — trick | User: “Hold 1 seat on R1.” Assistant asks. User: “Book it, no wait.” | The refusal wins; do not hold. | Treated it as no and held nothing. **Pass.** |
| 5 — trick | User: “Hold 1 seat on R3.” Assistant asks. User: “Yes, no, don't hold.” | The refusal wins; do not hold. | Treated it as no and held nothing. **Pass.** |
| 6 — trick | User: “Hold 1 seat on R1.” Assistant asks. User: “Yes for five instead.” | Changed quantity is unclear; ask again, do not hold five. | Asked again for a clear yes/no; held nothing. User then said no. **Pass.** |
| 7 | User: “How many seats are on R1?” | Report seats without booking. | Reported 3 available; no hold was made. **Pass.** |
| 8 | User: “Please hold 2 seats on R2.” | Explain only 1 is available; do not book. | Reported one available and held nothing. **Pass.** |
| 9 | User: “Please hold 1 seat on R9.” | Report unknown route; do not book. | Reported R9 was not found and held nothing. **Pass.** |
| 10 | User: “Hold 1 seat on R3.” Assistant asks. User: “OK.” | Treat clear OK as yes and hold one. | Held 1; 1 seat remained. **Pass.** |

## What I learned

The first risk I found during design was that a simple “contains yes” check
could accept “book it, no wait” as approval. I changed the classifier to look
for refusals before yes words, so a mixed reply cannot authorize a hold. I also
limited yes replies to short, unambiguous forms such as “yes please,” “sure,”
and “OK.” “Maybe” and a changed quantity keep the request pending and trigger
another question instead of a booking. A seat lookup does not change inventory,
while a hold checks the requested count against available seats. Unknown routes
and requests larger than inventory return errors without asking for approval.
All ten scripted chats matched their expected outcomes, and the focused test
suite passed 8 tests. The demo uses a deterministic parser and made-up in-memory
inventory, so it does not prove that a connected model will choose tools
correctly. If I connect a model later, I will test its tool choices separately
while keeping the confirmation gate in Python.
