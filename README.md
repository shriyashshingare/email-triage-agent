# Email Triage Agent

An AI inbox assistant. It reads new email, sorts it by category and urgency, pulls out order numbers, amounts and dates, and drafts a reply. **A human approves or edits every reply before it's sent.**

## Features
- **Sources:** IMAP (Gmail, Outlook, any provider) or a folder of `.eml` files. De-duplicates on Message-ID.
- **Triage:** category (support, sales, billing, partnership, spam, other), priority 1–4, sentiment, a 25-word summary and a reply draft.
- **Entities** come from regex (order IDs, money, dates). The regex is the source of truth, so a model can't invent an order number.
- **Safety:** the email body is treated as data (the system prompt ignores instructions inside it), the bot never promises refunds or dates, spam is auto-archived, and nothing is sent without approval.
- **Review queue API:** `GET /queue` (urgent first), `POST /queue/{id}` to approve, edit or reject. Approving twice returns 409.
- SMTP sending threads replies with `In-Reply-To`. Without SMTP settings it runs as a dry run.

## Quick start
```bash
pip install -e ".[dev]"
email-triage-agent examples/inbox            # CLI preview
uvicorn mailtriage.api:app --reload           # then POST /sync, GET /queue
```

```
[URGENT] billing     maria@clientco.com   Charged twice for order #A1B2C3  ['A1B2C3']
[normal] sales       tom@growthlabs.io    Pricing for 50 seats
[normal] support     aisha@retail.com     Can't log in
[normal] partnership ravi@media.co        Partnership idea
```

## Configuration
`ANTHROPIC_API_KEY`/`OPENAI_API_KEY` (LLM), `IMAP_HOST/USER/PASSWORD`, `SMTP_HOST/PORT/USER/PASSWORD/FROM`, `MAIL_DIR`, `TRIAGE_DB`.

## Tests
`pytest -q` runs 5 tests: classification of all 5 sample emails, entity extraction, prompt-injection resistance, queue de-duplication, priority ordering, approval state machine, and API status codes.
