# CampusHub

[![CI](https://github.com/ltnghia2422-bit/CampusHub/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/ltnghia2422-bit/CampusHub/actions/workflows/ci.yml)
[![CodeQL](https://github.com/ltnghia2422-bit/CampusHub/actions/workflows/codeql.yml/badge.svg?branch=main)](https://github.com/ltnghia2422-bit/CampusHub/actions/workflows/codeql.yml)

CampusHub is a web application for publishing, approving and registering for **free university events**. Students find events and reserve seats, organizers run their events, and administrators approve what becomes public.

It is a course project of Team T07 (Introduction to Software Engineering, HCMUS), built with a Waterfall process.

![CampusHub home page](docs/images/home.png)

## Table of contents

- [Project overview](#project-overview)
- [Key features](#key-features)
- [Technology stack and architecture](#technology-stack-and-architecture)
- [Getting started](#getting-started)
- [User guide](#user-guide)
- [Testing and quality assurance](#testing-and-quality-assurance)
- [Troubleshooting](#troubleshooting)
- [Project documentation](#project-documentation)
- [Development team](#development-team)

## Project overview

**Problem.** Event information at a university is scattered across social pages, emails, chat groups and separate sign-up forms. Students miss events or lose track of what they joined. Organizers juggle several tools and risk duplicate registrations or more registrations than seats. Administrators have no clear review step before an event is public.

**Solution.** One place with a single workflow:

```mermaid
flowchart LR
    A[Organizer creates a draft] --> B[Admin reviews it]
    B -->|Approve| C[Event is published]
    B -->|Reject with a note| A
    C --> D[Users register]
    D --> E[Organizer manages participants]
```

**Who uses it**

| User | What they get |
| --- | --- |
| Visitor | Browse, search and read published events |
| Registered user (no student ID) | Request a place; the request waits until student priority ends |
| Student (verified student ID, "MSSV") | Immediate confirmed seat, history, follow organizers, personal to-do list |
| Organizer | Create events, see registrants, send messages, check people in |
| Admin | Review events, manage accounts, student IDs, roles and tags, send system notices |

Organizer and Admin are permissions added to an account, so one person can hold several.

**Delivery status.** The application runs locally and is checked by automated tests in CI. It has not passed formal acceptance, and several PA5 deliverables are [still open](#pa5-deliverables-still-open).

## Key features

### Accounts and security
- Register and sign in with email and password; sessions expire after at most 60 minutes.
- Signing out revokes the session on the server.
- Five wrong passwords in a row lock the account for 15 minutes (extension), which slows password guessing.
- Permissions are checked by the backend on every request.

### Events
- Search by keyword, tags, date range and seat availability, so people find relevant events quickly.
- Draft, submit, approve or reject workflow, so only reviewed events are public.
- Changes to a published event are reviewed before they replace the live version.
- Cancelling an event requires a reason and notifies the people affected.

### Registration
- Seats cannot be oversold: capacity changes lock the event row in the database.
- Students with a verified ID are confirmed at once. Other users wait in a queue that is processed first come, first served, 72 hours before the event.
- Cancel a registration or withdraw a waiting request.

### Notifications
- In-app inbox with unread count.
- Follow an organizer to hear about their new events.
- Messages from organizers to participants and system notices from admins.
- Optional email copies (extension, disabled by default).

### Organizer and administrator tools
- Registrant list with search and filters.
- Approval queue with review history.
- Account, student ID, role, organizer-request and tag management.

### Extensions beyond the MVP

| Extension | What it does | Web UI |
| --- | --- | --- |
| Attendance check-in (F08-B) | Mark who attended and see the attendance rate | Yes |
| Statistics (F08-A) | Registration totals per event and per organizer | Yes |
| Study Corner to-do list (F09-A) | Plan tasks by semester and save events to them | Yes |
| Login lockout (F01-EXT) | Temporary lock after repeated failures | Yes |
| Email copies (F06-EXT) | Send notifications by SMTP or Resend | Preference switch |
| Event feedback and Q&A (F12) | Rate attended events and ask organizers questions | **No, API only** |

Not implemented: volunteer recruitment (F10), university portal lookup (F09-B) and cross-platform publishing (F11).

## Technology stack and architecture

| Area | Technology |
| --- | --- |
| Frontend | React 18, TypeScript, Vite, Tailwind CSS, React Router |
| Backend | Python 3.12+, FastAPI, Pydantic, SQLAlchemy 2, Alembic, Uvicorn |
| Database | PostgreSQL 15 |
| Authentication and authorization | bcrypt password hashes, JWT bearer tokens with server-side revocation, role and ownership checks |
| Testing | pytest, Vitest, Testing Library, Playwright |
| CI and tooling | GitHub Actions, CodeQL, Dependabot, Ruff, mypy (strict), ESLint, Prettier, Docker Compose (database only) |

```mermaid
flowchart TB
    Browser["React single-page app<br/>Vite dev server :5173"]
    subgraph API["FastAPI modular monolith :8000"]
        Router[Routers: validate requests] --> Service[Services: business rules] --> Repo[Repositories: database access]
    end
    DB[(PostgreSQL 15)]
    Mail["SMTP or Resend<br/>optional"]
    Tick["Release tick<br/>GitHub Actions, schedule disabled"]
    Browser -->|"/api via Vite proxy"| Router
    Repo --> DB
    Service -.-> Mail
    Tick -.->|shared secret| Router
```

```text
.
├── back-end/
│   ├── app/
│   │   ├── auth/            accounts, sessions, roles, student IDs, lockout
│   │   ├── core/            configuration, database, clock, errors, passwords, tokens
│   │   ├── events/          discovery, event lifecycle, reviews, tags, feedback and Q&A
│   │   ├── models/          SQLAlchemy models
│   │   ├── notifications/   inbox, follow, messages, email copies
│   │   ├── registrations/   registration, priority release, attendance, statistics
│   │   └── todos/           Study Corner
│   ├── alembic/             database migrations
│   └── tests/               unit and integration tests
├── front-end/
│   ├── src/                 admin, api, auth, events, notifications, registrations, todos, ui
│   └── tests/               Vitest component tests
├── qa/ch803/                Playwright browser checks
├── scripts/                 repository checks and the release tick
└── docs/                    project documents
```

More detail: [architecture notes](docs/ARCHITECTURE.md).

## Getting started

The commands are for **Windows PowerShell**. macOS and Linux differences are listed after each block.

### Requirements

| Software | Version |
| --- | --- |
| Git | any recent version |
| Python | 3.12 or newer |
| Node.js | 22.22.2+ or 24.15+ (older 22 and 24 releases print engine warnings) |
| Docker Desktop | with Docker Compose, running |

Ports 5173 (frontend), 8000 (backend) and 5432 (database) must be free. You may use an existing PostgreSQL 15 server instead of Docker.

### 1. Clone

```powershell
git clone https://github.com/ltnghia2422-bit/CampusHub.git
cd CampusHub
```

### 2. Configure the environment

```powershell
Copy-Item .env.example .env
python -c "import secrets; print(secrets.token_urlsafe(48))"
notepad .env
```

macOS/Linux: `cp .env.example .env`, then edit it with any editor.

In `.env`:

| Variable | What to do |
| --- | --- |
| `POSTGRES_PASSWORD` | Choose a local password, then put the same one in `DATABASE_URL` and `TEST_DATABASE_URL`. Use letters, digits, `-` or `_` to avoid URL escaping |
| `JWT_SECRET` | Paste the value generated above (32 characters minimum) |
| `SEED_ADMIN_EMAIL`, `SEED_ADMIN_PASSWORD` | Uncomment and set both to create the first admin. Password: 8 to 64 characters with a letter and a digit |
| `SEED_ELIGIBLE_MSSV` | Uncomment and set, for example `24000001,24000002,24000003`. These are the student IDs an admin can assign |

Optional variables:

| Variable | Default | Purpose |
| --- | --- | --- |
| `POSTGRES_USER`, `POSTGRES_DB`, `POSTGRES_PORT` | `campushub`, `campushub`, `5432` | Docker Compose database |
| `JWT_LIFETIME_MINUTES` | `60` | Session length, 1 to 60 |
| `BCRYPT_ROUNDS` | `12` | Password hashing cost, 10 to 15 |
| `CORS_ALLOW_ORIGINS` | `http://localhost:5173` | Origins allowed to call the API directly |
| `SCHEDULER_SECRET` | empty | Enables the internal release endpoint |
| `SEED_ADMIN_FULL_NAME` | `Administrator` | Name of the first admin |
| `EMAIL_ENABLED` and the `SMTP_*` / `RESEND_*` group | disabled | Email copies, see `.env.example` |
| `DB_POOL_SIZE` | `5` | Retained database connections per worker, 1 to 15 |

Never commit `.env`.

### 3. Start the database

```powershell
docker compose up -d --wait db
docker compose exec db createdb -U campushub campushub_test
```

The second command is needed once and only for backend tests. If you changed `POSTGRES_USER`, use that name.

### 4. Set up the backend, migrate and seed

```powershell
cd back-end
python -m venv .venv
.\.venv\Scripts\python -m pip install -e ".[dev]"

# Load ..\.env into this terminal. Repeat this in every new backend terminal.
Get-Content ..\.env | Where-Object { $_ -match '^\s*[A-Za-z_]\w*=' } | ForEach-Object { $k, $v = $_ -split '=', 2; [Environment]::SetEnvironmentVariable($k.Trim(), $v.Trim(), 'Process') }

.\.venv\Scripts\python -m alembic upgrade head
.\.venv\Scripts\python -m app.seed
```

macOS/Linux:

```bash
cd back-end
python3 -m venv .venv
.venv/bin/python -m pip install -e ".[dev]"
set -a; source ../.env; set +a
.venv/bin/python -m alembic upgrade head
.venv/bin/python -m app.seed
```

The seed adds 10 default tags and, if configured, the first admin and the eligible student IDs. It is safe to run again.

### 5. Start the application

Backend, in the terminal from step 4:

```powershell
.\.venv\Scripts\python -m uvicorn app.main:app --reload
```

Frontend, in a **second terminal** at the repository root:

```powershell
cd front-end
npm ci
npm run dev
```

macOS/Linux: use `.venv/bin/python` for the backend; the frontend commands are the same.

Optional: to process waiting requests by hand, set `SCHEDULER_SECRET` in `.env` before starting the backend, then:

```powershell
Invoke-RestMethod -Method Post http://127.0.0.1:8000/api/internal/registrations/release -Headers @{ 'X-Scheduler-Secret' = '<your secret>' }
```

macOS/Linux: `curl -X POST -H "X-Scheduler-Secret: <your secret>" http://127.0.0.1:8000/api/internal/registrations/release`

| What | Address |
| --- | --- |
| Website | http://localhost:5173 |
| API documentation (Swagger UI) | http://127.0.0.1:8000/docs |
| API documentation (ReDoc) | http://127.0.0.1:8000/redoc |
| Health check | http://127.0.0.1:8000/health |

### Accounts for a demo

The repository ships **no accounts or passwords**. The seed creates only the admin you configured in `.env`; create the others yourself. Suggested local set, with any password that follows the rules above:

| Account to register | Admin then does | Shows you |
| --- | --- | --- |
| (seeded admin from `.env`) | nothing | Reviews, accounts, tags, notices |
| `organizer@example.com` | assign MSSV `24000001`, tick **Organizer** | Creating and managing events |
| `student@example.com` | assign MSSV `24000002` | Instant registration, history, follow, Study Corner |
| `user@example.com` | nothing | The waiting queue for people without a student ID |

1. Register the three accounts at `/register`.
2. Sign in as the admin, open **Accounts**, choose **Edit**, then **Find eligible MSSV**, make the change, write a note and confirm.
3. As the organizer, create an event starting more than three days ahead and **Submit for review**.
4. As the admin, approve it under **Reviews**.
5. As the student or the user, open the event and choose **Register**.

### Stop and restart

Press `Ctrl+C` in the backend and frontend terminals, then from the repository root:

```powershell
docker compose stop db      # keeps your data
```

To restart, run `docker compose up -d --wait db`, reload `.env` in the backend terminal (step 4) and start both servers again.

`docker compose down -v` also **deletes all database data**.

## User guide

Step-by-step instructions for every role, with business limits and screenshots, are in **[docs/USER_GUIDE.md](docs/USER_GUIDE.md)**.

Quick start: open the home page and **click an event title** to see its details and the **Register** button.

| Capability | Visitor | User | Student | Organizer | Admin |
| --- | :-: | :-: | :-: | :-: | :-: |
| Browse and view events | ✓ | ✓ | ✓ | ✓ | ✓ |
| Register, cancel, notifications | | ✓ | ✓ | ✓ | ✓ |
| History, follow organizers, Study Corner | | | ✓ | with MSSV | with MSSV |
| Manage own events and participants | | | | ✓ | |
| Review events, manage accounts, notices | | | | | ✓ |

## Testing and quality assurance

Run backend tests only against a dedicated test database: they **drop every table** in `TEST_DATABASE_URL`.

### Backend

From `back-end/`, with `.env` loaded:

```powershell
.\.venv\Scripts\python -m ruff check .
.\.venv\Scripts\python -m ruff format --check .
.\.venv\Scripts\python -m mypy app
.\.venv\Scripts\python -m pytest
```

macOS/Linux: replace `.\.venv\Scripts\python` with `.venv/bin/python`.

### Frontend

From `front-end/`:

```powershell
npm run lint
npm run format:check
npm run typecheck
npm test
npm run build
```

### Repository scripts

From the repository root:

```powershell
python -m unittest discover -s scripts/tests
```

### Browser (end-to-end) checks

The Playwright runner in `qa/ch803/` covers registration, waiting, cancellation and lost-response recovery. It builds nothing itself and needs its own empty database named `qa_ch803_test`. From the repository root, with the backend installed (step 4) and the database running:

```powershell
docker compose exec db createdb -U campushub qa_ch803_test
npm --prefix front-end ci
npm --prefix front-end run build
cd qa/ch803
npm ci
npx playwright install chromium firefox
$env:TEST_DATABASE_URL = 'postgresql+psycopg://campushub:<password>@127.0.0.1:5432/qa_ch803_test'
$env:QA_CHANNELS = 'chromium,firefox'
cd ../../back-end
.\.venv\Scripts\python -m pytest ../qa/ch803/browser.py -q
```

macOS/Linux: set the two variables with `export`, and use `.venv/bin/python`. Without `QA_CHANNELS` the runner expects installed Chrome and Edge as well. Details: [qa/ch803/README.md](qa/ch803/README.md) (in Vietnamese).

### CI/CD

| Workflow | Runs on | Does |
| --- | --- | --- |
| [ci.yml](.github/workflows/ci.yml) | pull requests and pushes to `main` | Backend lint, types, migrations, tests; frontend lint, format, types, tests, build; script tests |
| [codeql.yml](.github/workflows/codeql.yml) | pull requests, `main`, weekly | Static security analysis |
| [ch803.yml](.github/workflows/ch803.yml) | related pull requests, manual | Browser checks on Chromium and Firefox |
| [release-tick.yml](.github/workflows/release-tick.yml) | manual only | Calls the release endpoint; its schedule is disabled until a deployment exists |

There is no automated deployment.

### Security testing

Automated tests cover authorization, CORS and unsafe input. The review is recorded in [the security review](docs/management/reports/ch-807-security-review.md) (in Vietnamese). `pip-audit` and `npm audit` run in CI as warnings only.

### Limits of what has been verified

These are three different things, and only the first two are largely in place:

| Level | State |
| --- | --- |
| Implementation | The MVP features above exist in the code |
| Automated unit, integration and browser tests | Run locally and in CI |
| Acceptance against the PA4 test plan | **Not completed.** PA4 results have not been signed off on a release candidate |

Also not verified: HTTPS/TLS and behaviour on a hosted environment (nothing is deployed), and real email delivery.

### PA5 deliverables still open

| PA5 asks for | State in this repository |
| --- | --- |
| Official release tag (for example `v1.0.0`) | Not created |
| Public URL of the deployed system, with test accounts for graders | Not available. The team lead decided in [#67](https://github.com/ltnghia2422-bit/CampusHub/issues/67) not to require cloud deployment for this milestone; that decision concerns deployment scope, and the course deliverable itself remains to be confirmed |
| Demo video of at most 10 minutes on the deployed system | Not in this repository |
| Final PA5 report | Not in this repository; only a draft of the implementation section |

## Troubleshooting

| Symptom | Likely cause and fix |
| --- | --- |
| `password authentication failed` | Passwords in `.env` differ; or another PostgreSQL already owns port 5432; or the Docker volume was created with an older password. Check the port with `netstat -ano \| findstr :5432` (macOS/Linux: `lsof -i :5432`), change `POSTGRES_PORT` and both URLs to `5433`, or reset local data with `docker compose down -v` |
| `connection refused` to the database | Docker Desktop is not running or the container is stopped: `docker compose up -d --wait db` |
| `port is already allocated` | Change `POSTGRES_PORT` and the port in both database URLs |
| `Field required` for `database_url` or `jwt_secret` | `.env` is not loaded in this terminal. Repeat the loading command from step 4 |
| `JWT_SECRET must have at least 32 characters` | Replace `change-me` with a generated secret, then reload `.env` |
| `relation ... does not exist` | Run `python -m alembic upgrade head` with the same `DATABASE_URL` as the backend |
| Page loads but every action says the server cannot be reached | Backend is not on port 8000. Vite forwards `/api` to `http://127.0.0.1:8000` (see `front-end/vite.config.ts`); free that port and restart the backend |
| Browser reports a CORS error | Only happens when calling the backend directly from another origin. Add that exact origin to `CORS_ALLOW_ORIGINS` and restart |
| Vite starts on 5174 | Port 5173 is busy. The proxy still works; open the address Vite prints |
| Signed out unexpectedly | Sessions last at most 60 minutes. Sign in again |
| `Too many failed attempts` | Wait 15 minutes. There is no manual unlock screen |
| Cannot sign in as the seeded admin | Set both `SEED_ADMIN_*` variables, reload `.env` and run the seed again. The seed never changes an account that already has that email |
| An MSSV cannot be assigned | It must be listed in `SEED_ELIGIBLE_MSSV` (run the seed again after editing) and not belong to another account |
| Tables disappeared after running tests | `TEST_DATABASE_URL` pointed at your application database. Point it at `campushub_test` |

## Project documentation

Most documents are written in Vietnamese or were submitted as course deliverables.

| Document | Location |
| --- | --- |
| PA1: project proposal and plan | [PDF](docs/PA/PA1-ProjectProposal-Plan_final.pdf) |
| PA2: software requirements | [PDF](docs/PA/PA2-SoftwareRequirementsSpecification.pdf) |
| PA3: software design | [PDF](docs/PA/PA3-SoftwareDesign.docx.pdf) |
| PA4: test plan and test cases | [PDF](docs/PA/PA4-TestPlan-TestCases.pdf) |
| PA5: implementation (draft section) and retrospective | [implementation draft](docs/management/reports/pa5-implementation-draft.md), [retrospective PDF](docs/template/Q5_PA5.pdf), [showcase slides](docs/presentation/CampusHub-PA1-PA5-Showcase.pptx) |
| Extended features | [PDF](docs/Additional/T%C3%ADnh%20n%C4%83ng%20n%C3%A2ng%20cao.pdf), [traceability](docs/traceability-extensions.md), [change request #180](https://github.com/ltnghia2422-bit/CampusHub/issues/180) |
| API documentation | Swagger UI at `/docs` on a running backend; [F04/F05 OpenAPI file](docs/design/F04-F05-openapi.json) |
| AI usage log | [AI-LOG.md](docs/ai-usage/AI-LOG.md) |
| Contributing and status | [CONTRIBUTING.md](CONTRIBUTING.md), [testing rules](docs/TESTING.md), [status](docs/STATUS.md) |

## Development team

Team T07. Roles follow the PA1 proposal; implementation areas follow [the task assignment](docs/management/Task_Asignment.md).

| Member | Student ID | Role | Main implementation area |
| --- | --- | --- | --- |
| Lưu Trọng Nghĩa | 24127463 | Team Lead | Events backend, review and documentation management |
| Nguyễn Trường Sơn | 24127233 | Developer | Core, data models, authentication |
| Phạm Nhựt Anh | 24127014 | Tester | Registration backend and testing |
| Ngô Trung Nghĩa | 19127484 | Business Analyst | Notifications and approval backend |
| Hoàng Anh Quân | 24127111 | Designer | Frontend and user experience |

This table records planned assignment, not a measure of individual contribution.
