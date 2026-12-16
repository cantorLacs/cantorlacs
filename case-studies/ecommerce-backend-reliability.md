# Production reliability and internal tools for an e-commerce back end

> **Professional work · private repository** · 2025–2026 · Python, Django, Celery, Redis, PostgreSQL, Shopify, Google Calendar
> Built with an AI coding assistant. I diagnosed the production issues, chose the fixes, and reviewed and tested every change.

## Context

A fine-jewelry company runs a large Django back end behind its Shopify storefront.
It powers the custom-jewelry builder pages, appointment booking, an internal team board and scheduled jobs.
The codebase dates from 2023, and most of it was written before I joined.
My work focused on three things: making production reliable, fixing the booking flow, and building internal tools for the marketing and operations teams.

```mermaid
flowchart LR
    SF[Shopify storefront] --> DJ[Django on ASGI<br/>jewelry builder · booking · team board]
    DJ <--> R[(Redis<br/>cache + task broker)]
    DJ <--> PG[(PostgreSQL)]
    DJ --> CW[Celery worker]
    CB[Celery beat<br/>own process + supervisor] --> CW
    DJ --> EXT[Google Calendar · Shopify Admin API<br/>Gemini / OpenAI · Slack]
    BR[Browser] -- presigned upload --> S3[(S3-compatible storage)]
    INT[Internal sales system] -- token APIs --> DJ
```

## Production problems I fixed

| Symptom | Root cause | Fix |
|---|---|---|
| Redis rejected connections under load | Under ASGI, connections piled up past the 250-client limit | A connection pool per process. A Redis failure is now treated as a cache miss, not a crash. |
| Clearing the cache wiped queued background jobs | The cache and the Celery broker shared one Redis database | A targeted `SCAN`/`UNLINK` instead of `FLUSHDB` |
| Scheduled jobs stopped silently after a database restart | The scheduler died but the service still looked healthy | Celery beat in its own process, under a fail-fast supervisor |
| Uploads over 200 MB timed out | Files went through the app server | Direct-to-storage presigned uploads from the browser |
| Workers killed for running out of memory | Whole files were loaded into RAM | Streaming, or spilling to disk |
| Interactive tools waited behind multi-hour jobs | 4 worker slots were shared with long-running scrapers | Threads for interactive work, with heartbeats and stale-job detection |
| Bookings blocked during Shopify calls | External calls ran inside the database transaction | Calls deferred until after the commit |

## Appointment booking

Customers book appointments that sync with Google Calendar. The flow had several bugs:

- Stale calendar events stayed behind.
- Double bookings got through.
- A "reschedule" quietly created a new booking.
- Visitors who were not signed in got server errors.

I rebuilt calendar sync so it finds and deletes events wherever they actually are, and added duplicate detection and an explicit reschedule step with confirmation.
I also added newsletter opt-in that complies with Quebec's Law 25 and Canada's anti-spam law (CASL), and a token-protected availability API for an internal system.
Personal details travel in encrypted tokens, never in URL parameters.

To test this, I wrote a **stateful fake Google Calendar**. Half of its 14 scenarios fail without the fixes, so the tests prove the bugs are gone.

## Internal tools

A plug-in "Tools" framework inside the team board, with six tools that replaced manual work:

- **Bulk Pinterest pins:** image file name → product → live Shopify data → catalog CSV.
- **Image and video prep** with ffmpeg and Pillow, uploaded directly to storage.
- **An AI image-reference editor** using OpenAI and Gemini, with model fallback and automatic geometry checks that retry on failure.
- **An hourly feed watcher** that matches criteria, sends a daily digest and messages people on Slack.
- **Reminders** that stay correct across daylight-saving changes and never fire twice.
- **Link previews** protected against server-side request forgery (SSRF).

I also built **an AI alt-text pipeline**. It audits the store's images and videos and writes alt text with Gemini to a CSV for review before anything is applied.
Every Gemini call in the codebase goes through **a shared cost ledger with a dashboard**.

## Results

- **About 840 automated tests added**, roughly 87% of the project's current test suite.
- **124 commits** and about 57k lines, not counting generated fixtures.
- Seven classes of production failure removed, each with a regression test.

## Stack

Python · Django (ASGI) · Celery + Celery Beat · Redis · PostgreSQL · Shopify Admin GraphQL API · Google Calendar API · Gemini · OpenAI · Slack API · S3-compatible storage (boto3, presigned uploads) · ffmpeg · Pillow · htmx · Django tests
