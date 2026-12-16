# Replacing a 15-year-old desktop CRM with a bilingual web platform

> **Professional work · private repository** · Aug–Dec 2026 · Python, Django, PostgreSQL, SQL Server, Shopify, Microsoft Entra ID
> Built with an AI coding assistant. I owned the architecture, the decisions and the rollout, and I reviewed and tested every change.

## The problem

A fine-jewelry company ran its operations on a Windows-only desktop CRM/ERP backed by SQL Server:

- About **300 tables and 15 years of data**: customers, orders, inventory, stones and production.
- It ran on **one office workstation**, and only in English, while the team also works in French.
- The schema declared only **83 of about 388** real relationships between tables.
- E-commerce orders came in through an emailed-JSON importer whose source code no longer existed.

The goal was a **bilingual web platform that replaces it module by module**, while the old system keeps running in parallel the whole time.

## Architecture

```mermaid
flowchart LR
    subgraph Office network
        L[(Legacy SQL Server<br/>restored daily from backup)]
        W[Linux worker<br/>systemd timers]
        L --> W
    end
    subgraph Cloud
        P[(PostgreSQL)]
        D[Django web app<br/>EN / FR]
        P --- D
    end
    W -- "refresh, land, sync,<br/>parity checks, backups" --> P
    S[Shopify<br/>GraphQL + webhooks] <--> D
    G[Product spreadsheets] --> W
    M[Microsoft Entra ID<br/>+ Graph mail] <--> D
    D -- alerts --> K[Slack]
    D -- mirror records --> L2[Legacy inbox<br/>via Mailgun]
    U[Staff browsers,<br/>boutique iPads,<br/>RFID-scanning phones] --> D
```

The cloud app cannot reach the legacy database, which only exists on the office network.
So an on-site Linux worker **pushes data up** on a schedule, and the web app never connects to the legacy system.

## What I built

- **Secure go-live:**
  - A deny-by-default login gate on every page.
  - Microsoft Entra ID sign-in with admin approval.
  - Cloud deployment, and a refusal to serve a database that is missing or not migrated.
- **A nightly data pipeline:**
  - A refresh from the legacy database, the product spreadsheets and Shopify.
  - Moved from an office PC to a Linux worker with systemd timers.
  - A web console that shows job status, logs and a timeline.
- **Product master, my largest area:**
  - Every part of a product record has exactly one owner. Some parts are synced from the spreadsheets and read-only; others are "taken over" and edited in the web app.
  - Changes are published to Shopify only when they differ, and new store pages start as drafts.
  - Product webhooks are applied as they arrive.
- **Shopify order intake:** webhooks verified with HMAC signatures, an hourly catch-up poll, and a reconciliation that flags orders the legacy system never created.
- **Walk-in clients and leads:**
  - A visit form for sellers and a kiosk mode for shared boutique iPads.
  - Sellers send client email from their own Outlook through Microsoft Graph, with tokens stored encrypted.
  - Abuse limits: hourly send limits per seller, re-authentication before sending, and protection against unsafe image URLs (SSRF).
- **RFID tag pages** for physical pieces, with Slack alerts when a watched piece is scanned.
- **Off-site backups** of the database and the file storage, with a restore-drill script and an alert when a backup is late.
- **Phase 1 of the legacy re-platforming:**
  - A raw copy of the legacy tables with SHA-256 row hashing, a change log and soft deletes.
  - Core models keyed by the legacy primary keys.
  - A parity checker, a schema-drift alarm and 10 architecture decision records.

## Key decisions

| Decision | Why |
|---|---|
| An on-site worker that pushes to the cloud | The legacy database is only reachable on the office network. |
| One writer per table | The nightly legacy mirror and the features built in the web app never overwrite each other. |
| Stable legacy keys instead of wipe-and-reload | The nightly rebuild was dropping about 5,900 rows and breaking about 15,000 references. |
| Land raw data first, then transform | It gives an auditable, diffable history and catches hard deletes and schema changes. |
| Ship new jobs switched off, turn them on after green runs | The system the team uses every day is never disrupted. |
| Tag URLs are a permanent contract | A written RFID chip cannot be updated later. |
| A privacy review before legacy personal data reaches the cloud | Sensitive columns are excluded from the copy. |
| Run the new cost engine "in shadow" | It is compared against the current numbers before anything relies on it. |

## Results

- **13 of the platform's 20 Django apps**, with about **94 models** and **80 migrations**.
- **About 2,280 automated tests** in the project; I added the test suites, and most tests cover my apps.
- **Fully bilingual** (EN/FR), with about 2,440 translated strings.
- First raw copy: **27 tables and 88,732 rows in 116 s**. The core sync rebuilds 23 tables (about 80k rows) in **about 2 s**.
- Schema-drift monitoring covers **306 legacy tables**.
- **135 pull requests** shipped while the old system kept running.

## Stack

Python · Django · PostgreSQL · SQL Server (pyodbc) · Shopify Admin API (GraphQL, webhooks) · Microsoft Entra ID + Graph · Mailgun · Slack API · Google Sheets · S3-compatible storage · systemd · Waitress + WhiteNoise · Cloudflare Tunnel · Django tests
