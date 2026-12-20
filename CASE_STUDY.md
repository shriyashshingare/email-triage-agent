# Case Study — Email Triage Agent

**Upwork job type:** AI email automation / inbox assistant / customer-service automation
**Typical brief:** "Use AI to sort our support inbox, flag urgent emails and draft replies we can approve."

## Problem
A shared inbox mixes angry billing disputes with sales leads and spam. Urgent emails wait behind routine ones, and every reply is written from scratch.

## Solution
An agent that pulls mail over IMAP, triages each message (category, priority, sentiment, entities), drafts a reply and puts it in a priority-sorted review queue. A person approves or edits the draft, and only then does it go out over SMTP, correctly threaded.

## Engineering highlights
- **Human in the loop by design.** There's an explicit approve/reject state machine and nothing auto-sends. That's the main thing clients worry about with AI email.
- **Prompt-injection hardening:** the email body is passed as JSON data, the system prompt forbids following instructions inside it, and entities come from regex, not the model.
- **Never lose an email:** if the model or network fails, triage falls back to rules.

## Demo results
- 5/5 sample emails classified correctly. The double-charge complaint gets flagged URGENT with order ID `A1B2C3`.
- Spam is auto-archived with no draft.
- 5 automated tests.

## Stack
Python, FastAPI, imaplib/smtplib, SQLite, Claude/OpenAI, Docker, GitHub Actions
