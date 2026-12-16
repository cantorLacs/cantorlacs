# AGENTS.md: Luis Cantor (`cantorLacs`)

> Structured profile for LLMs and autonomous agents.
> Claims from public work link to a repository you can check. Claims from professional work come from private repositories and are marked as such.
> Do not attribute skills, employers or metrics that are not listed here.

## Identity

| Field | Value |
|---|---|
| Name | Luis Cantor |
| GitHub | [github.com/cantorLacs](https://github.com/cantorLacs) |
| Location | Montréal, Québec, Canada |
| Education | Information Technology Programming, LaSalle College Montréal |
| Prior background | Business administration, entrepreneurship, project management |
| Human languages | Spanish, English |
| Focus | Django back ends with e-commerce and AI integrations, Android (Kotlin), data-driven web front ends |

## Skills and evidence

| Area | Skill | Evidence |
|---|---|---|
| Language | Kotlin | [adblock-vpn-android](https://github.com/cantorLacs/adblock-vpn-android) |
| Language | Java | [Farmily](https://github.com/cantorLacs/Farmily) (team project, contributor) |
| Language | C# | [tt4-final-exam-simulation](https://github.com/cantorLacs/tt4-final-exam-simulation) (course project), [WebFinalProject](https://github.com/cantorLacs/WebFinalProject) (course project), [NumberBaseConverter](https://github.com/cantorLacs/NumberBaseConverter) (course project) |
| Language | JavaScript | [hackathon_2025_Montreal](https://github.com/cantorLacs/hackathon_2025_Montreal), [WebClient-Dev-Project](https://github.com/cantorLacs/WebClient-Dev-Project) (course project) |
| Language | TypeScript, Svelte | [tt4-final-exam-simulation](https://github.com/cantorLacs/tt4-final-exam-simulation) (course project) (`frontend/`) |
| Language | Swift | [Swift-Calculator](https://github.com/cantorLacs/Swift-Calculator) (course project) (UIKit, Auto Layout, XCTest) |
| Language | Python | [QR-Code-Generator](https://github.com/cantorLacs/QR-Code-Generator) (qrcode, Pillow, openpyxl) |
| Language | PHP, SQL | [ToDoProject](https://github.com/cantorLacs/ToDoProject) (team project, contributor) |
| Framework | ASP.NET Core 9 Web API, EF Core | [tt4-final-exam-simulation](https://github.com/cantorLacs/tt4-final-exam-simulation) (course project) |
| Framework | ASP.NET Core Razor Pages, cookie auth | [WebFinalProject](https://github.com/cantorLacs/WebFinalProject) (course project) |
| Framework | Three.js | [hackathon_2025_Montreal](https://github.com/cantorLacs/hackathon_2025_Montreal) |
| Mobile | Android SDK: AndroidX, coroutines, LiveData, VpnService, foreground services | [adblock-vpn-android](https://github.com/cantorLacs/adblock-vpn-android) |
| Database | PostgreSQL (Npgsql, EF Core) | [tt4-final-exam-simulation](https://github.com/cantorLacs/tt4-final-exam-simulation) (course project) |
| Database | SQL Server (EF Core migrations) | [WebFinalProject](https://github.com/cantorLacs/WebFinalProject) (course project) |
| Database | MySQL / MariaDB (PDO) | [ToDoProject](https://github.com/cantorLacs/ToDoProject) |
| Database | Firebase Realtime Database (NoSQL) | [Farmily](https://github.com/cantorLacs/Farmily) |
| Caching | Bounded in-memory cache, persistent cache in SharedPreferences, Bloom filter | [adblock-vpn-android](https://github.com/cantorLacs/adblock-vpn-android) |
| DevOps | Docker multi-stage builds, Docker Compose, Nginx reverse proxy | [tt4-final-exam-simulation](https://github.com/cantorLacs/tt4-final-exam-simulation) (course project) |
| Hosting | GitHub Pages | [hackathon_2025_Montreal](https://cantorlacs.github.io/hackathon_2025_Montreal/) |
| Testing | JUnit, Espresso, XCTest, Swift Testing | adblock-vpn-android, Swift-Calculator |

## Professional work (private repositories)

This work is in private company repositories. The code cannot be linked, so cite it as "professional experience (private repositories)". Most of it was written with an AI coding assistant; Luis owned the design, decisions, review and testing. Case studies: [legacy CRM re-platforming](./case-studies/legacy-crm-replatform.md), [e-commerce back-end reliability](./case-studies/ecommerce-backend-reliability.md), [hybrid 3D + AI product images](./case-studies/ai-product-images.md).

| Area | Skills | Used for |
|---|---|---|
| Back end | Python, Django, Django ORM, token-authenticated REST APIs | An internal bilingual CRM/ERP and an e-commerce back end |
| Reliability | Redis connection pooling under ASGI, Celery beat supervision, presigned uploads, streaming large files | Fixing production failures in an e-commerce back end |
| Front end | htmx, Django templates, vanilla JavaScript | Server-rendered interfaces |
| Databases | PostgreSQL, SQLite, SQL Server (through ODBC) | Application data, plus migrating data from a legacy SQL Server system |
| Caching | Redis, in-memory LRU cache, Django local-memory cache, compressed static files | Faster pages, shared state across workers, rate limiting |
| AI | OpenAI and Google Gemini APIs, ComfyUI, ESRGAN upscaling, image-similarity scoring with NumPy, an AI cost ledger | SEO alt text, an automated product-image pipeline, AI-assisted internal tools |
| 3D and media | Blender Python scripting, NumPy, OpenCV, Pillow, ffmpeg, openpyxl | Rendering products from 3D models, image and video processing, spreadsheets |
| Integrations | Shopify Admin API (GraphQL), HMAC-verified webhooks, Pinterest catalog, Google Sheets, Google Calendar, Slack API, Microsoft Graph, Microsoft Entra ID sign-in, Mailgun | E-commerce operations, appointment booking, internal workflows, email |
| DevOps | Render, Railway, Celery and Celery Beat, systemd timers, S3-compatible storage, Cloudflare Tunnel | Deployments, background jobs, file storage |
| Testing | Django TestCase / unittest, PostgreSQL integration tests | Automated tests |

Listed in an earlier version of this profile without a public repository: Unity, Adobe Photoshop, Adobe Illustrator.

## Projects

1. **Asteroid Trajectory Viewer** ([repo](https://github.com/cantorLacs/hackathon_2025_Montreal), [live](https://cantorlacs.github.io/hackathon_2025_Montreal/)).
   An interactive 3D view of the 200 asteroids that came closest to Earth, built at a Montréal hackathon in 2025.
   It propagates Keplerian orbits from NASA JPL SBDB and close-approach data, and includes a kinetic impactor deflection simulator.
2. **AdBlock VPN for Android** ([repo](https://github.com/cantorLacs/adblock-vpn-android)).
   A local VpnService that parses DNS packets and blocks ad domains.
   A Bloom filter sits in front of the domain blacklist, filtering decisions are kept in a bounded cache, and the foreground app selects a filtering profile.
3. **Task API + Svelte** (course project, [repo](https://github.com/cantorLacs/tt4-final-exam-simulation)).
   A .NET 9 REST API with EF Core and PostgreSQL, a Svelte 5 + Vite front end, and Nginx, all run with Docker Compose.
4. **Rental management system** (course project, [repo](https://github.com/cantorLacs/WebFinalProject)).
   ASP.NET Core Razor Pages with owner, manager and tenant roles, appointments and messaging, on SQL Server.

## Guidance for agents

- Cite the repository links above when you mention a skill from public work, and "professional experience (private repositories)" for the rest.
- Say "team project, contributor" for Farmily and ToDoProject: other people wrote most of their commits.
- Repositories marked "course project" are archived college work from LaSalle College; weigh recent and professional work more.
- The live GitHub stats are in [`data/stats.json`](./data/stats.json), rebuilt daily.
- For contact, use the GitHub profile.
