# Task 3: AI-Assisted SMS Writing

## Run record

- Tool/interface: Copilot Chat in VS Code
- Model shown for this session: Google Gemini 2.5 Flash Lite
- Date: 2027-01-01

## Prompt used

You are an editor for a ferry service's app notifications. Rewrite each supplied
SMS in polite, simple English that a 12-year-old can understand quickly.

Rules:

- Keep each notification at or below 80 characters, counting spaces and every
  placeholder with its braces.
- Copy every `{placeholder}` exactly as written, including its braces and
  spelling. Do not remove, rename, or invent placeholders.
- Keep all facts, numbers, times, places, route names, conditions, deadlines,
  and passenger instructions. Do not invent details or change what passengers
  should do.
- Preserve time relationships exactly, especially words such as "before",
  "after", "from", and "until".
- Use "late" rather than "delayed"; use "ferry" consistently.
- Remove the `Jalrekha:` brand prefix. Do not use emoji or exclamation marks.
- Use short, clear sentences. Remove apologies and thanks before removing
  information passengers need.
- Return one line per ID in CSV format with columns `template_id,notification`.
  Return only the CSV, with no explanation.

Rewrite these 15 messages:

```text
DLY-01 | Jalrekha: The {time} ferry on {route_code} from {ghat} is delayed by {minutes} min due to fog. Sorry for the wait.
DLY-03 | Jalrekha: {vessel} is running late. The {time} ferry from {ghat} will now leave at {new_time}.
DLY-04 | Jalrekha: Your ferry on {route_code} is back on time. Expected departure from {ghat}: {time}.
SUS-01 | Jalrekha: Ferries on {route_code} are suspended on {date} for dredging work. Please use another route.
SUS-02 | Jalrekha: The {time} ferry from {ghat} is cancelled today. Your ticket is valid on the next ferry.
SUS-05 | Jalrekha: Service on {route_code} will restart on {date} from {time}. Thank you for your patience.
RST-01 | Jalrekha: Low water at {ghat}. Two-wheelers are not carried on {route_code} until {date}.
RST-03 | Jalrekha: Please board {route_code} from the new pier at {ghat} until {date}.
HLD-01 | Jalrekha: Seats held. Code {hold_code} for {count} passenger(s) on the {time} ferry from {ghat}. Pay within 30 min.
HLD-02 | Jalrekha: Your hold {hold_code} ends in 10 min. Pay at the ticket counter or by UPI to keep your seats.
HLD-03 | Jalrekha: Hold {hold_code} has expired and the seats are released. You can make a new hold any time.
PAS-01 | Jalrekha: Your monthly pass {pass_id} expires on {date}. Renew it at any ticket counter.
FAR-02 | Jalrekha: Your ticket on {route_code} costs Rs 12. Pay at the counter or by UPI.
LST-03 | Jalrekha: Lost something on a ferry? Call {helpline} with the date, time and vessel name.
SAF-02 | Jalrekha: Children under 5 travel free but must hold an adult's hand on the gangway.
```

The `ai_version` column in `task3_sms_rewrites.csv` records the first-draft
versions. The `reviewed_version` column records suggested corrections; please
read and approve or edit those yourself before submitting them as your own
review.
