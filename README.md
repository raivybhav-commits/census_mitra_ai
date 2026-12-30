# Census Mitra AI

**Your Multilingual Smart Companion for Census Awareness**  
Target Pilot: **Kasaragod, Kerala** • Languages: **Malayalam (`ml`), English (`en`), Kannada (`kn`)**

> **Important Disclaimer:** Census Mitra AI is an **independent educational & civic-awareness prototype**. It is **not** an official Government of India or Census of India service unless formally authorised. It must **never** collect household census responses, Aadhaar numbers, OTPs, PAN, or confidential census data. All seeded sample records marked `DEMO` are illustrative data for demonstration and testing.

---

## Key Features & Seven Core Modules

1. **AI Census Assistant (`/assistant`)** — RAG-grounded Q&A retrieving **only approved documents**, checking evidence sufficiency, attaching source titles/versions/links, and refusing to fabricate official dates or facts.
2. **Multilingual Voice Assistant (`/voice`)** — Modular ASR/TTS adapters supporting browser Web Speech API + clearly labelled DEMO multilingual prompts with animated waveform and instant read-aloud.
3. **Census Myth Buster (`/myth-buster`)** — Cautious 4-verdict fact-checking (`supported`, `contradicted`, `misleading` [context missing], `unverified`) with citations and caution notes.
4. **Census Learning Hub (`/learning-hub`)** — Interactive 3D flashcards with exploration progress + multilingual quizzes with server-side grading, explanations, and awareness badges.
5. **Public Information Centre (`/public-updates`)** — Reviewed `DEMO` announcements for Kasaragod, category filters, and public registry of approved RAG knowledge sources.
6. **AI Simplify & Translate (`/simplify-translate`)** — Plain-language simplification (`simple`, `very_simple`, `bullets`) and trilingual EN / ML / KN translation with reading-level badges, copy, and read-aloud.
7. **Accessibility Assistant (`/accessibility`)** — Persistent font scaling (90%–135%), high-contrast mode, dyslexia-friendly typography (`Atkinson Hyperlegible`), wide line spacing, reduced motion, screen-reader live announcements, and keyboard navigation tips.

### Additional Public Pages
- **Home (`/`)**, **About (`/about`)**, **Contact (`/contact`)** (consent-gated & PII-protected)

### Role-Based Admin Portal (`/admin`)
- **Overview & Analytics**: Recharts visualizations (14-day trend, module breakdown, language split, myth verdicts) — strictly aggregate & privacy-safe.
- **Documents & RAG Ingestion**: Ingest new documents, file upload endpoint, chunking/embedding, source versioning, Reviewer approval/archiving, full re-index.
- **Announcements Workflow**: Draft → Submit for Review → Approve/Publish/Archive with revision history.
- **FAQs Management**: Create and delete multilingual FAQs.
- **Feedback & Inquiries**: Review user ratings and safe contact inquiries.
- **Audit Logs & Retention Settings**: Track admin actions, inspect runtime provider modes, configure retention days, and trigger log purge.

---

## Architecture

- **Frontend**: React 18 + TypeScript + Vite + Tailwind CSS + Lucide Icons + Recharts + Framer Motion
- **Backend**: Python + FastAPI + SQLAlchemy 2.0 + Alembic + Pydantic v2
- **Database**:
  - Zero-config **SQLite** by default locally (`census_mitra.db`)
  - **PostgreSQL + pgvector** production-ready via `DATABASE_URL` & `docker-compose.yml`
- **RAG & Vector Store Adapters**:
  - `local_hybrid` (zero-dependency multilingual sparse + cross-lingual concept cosine similarity)
  - Pluggable `chroma` and `pgvector` adapters selectable via `VECTOR_STORE_BACKEND`
- **LLM & Speech Provider Adapters**:
  - `demo` mode (clearly labelled, grounded, zero credentials required)
  - `openai`, `gemini`, `ollama` adapters selectable via env vars
  - `bhashini` & browser Web Speech ASR/TTS adapters
- **Multi-Agent Backend Orchestrator** (`backend/app/agents/orchestrator.py`):
  - `InformationAgent`, `LanguageAgent`, `VoiceAgent`, `VerificationAgent`, `EducationAgent`, `ContentAgent`
- **Optional Automation**: n8n webhook dispatcher + sample workflow in [`n8n/census_mitra_workflows.json`](n8n/census_mitra_workflows.json)
- **Privacy & Security**:
  - Active client-side & server-side PII guardrails blocking Aadhaar, OTP, PAN, bank IDs, and household survey submissions
  - PBKDF2-SHA256 password hashing & HS256 JWT RBAC authentication
  - Sliding-window rate limiting middleware & security headers
  - One-way salted IP hashing in aggregate telemetry logs

---

## Quick Start (Local Development)

### 1. Backend (FastAPI)
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
.\.venv\Scripts\uvicorn app.main:app --reload --port 8000
```
- API Docs (Swagger UI): `http://localhost:8000/docs`
- Health Check: `http://localhost:8000/api/v1/health`
- First startup automatically creates tables and seeds clearly labelled `DEMO` data.

### 2. Frontend (React + Vite)
```powershell
cd frontend
npm install
npm run dev
```
- App URL: `http://localhost:5173`

### 3. Optional Full Docker Stack (PostgreSQL + pgvector + Backend + Frontend + n8n)
```bash
cp .env.example .env
docker compose up --build
# Include optional n8n automation:
docker compose --profile automation up --build
```

---

## DEMO Admin Credentials (For Prototype Testing)

| Role | Email | Password | Permissions |
|---|---|---|---|
| **Super Admin** | `admin@censusmitra.demo` | `Admin@2026!` | Full access, settings, retention purge |
| **Content Admin** | `content@censusmitra.demo` | `Content@2026!` | Upload docs, create drafts, manage FAQs |
| **Reviewer** | `reviewer@censusmitra.demo` | `Review@2026!` | Approve/publish/archive docs & notices |
| **Analyst** | `analyst@censusmitra.demo` | `Analyst@2026!` | Read-only analytics & audit logs |

---

## Core API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/api/v1/health` | Service status, active providers, mode (`demo`/`live`) |
| `POST` | `/api/v1/assistant/ask` | RAG-grounded Q&A with citations & sufficiency check |
| `POST` | `/api/v1/voice/query` | Voice transcript query + concise spoken output |
| `POST` | `/api/v1/voice/tts` | Speech synthesis adapter metadata |
| `POST` | `/api/v1/myths/check` | Cautious 4-verdict myth check |
| `GET` | `/api/v1/myths` | Reviewed myth-check library |
| `GET` | `/api/v1/faqs` | Approved trilingual FAQs |
| `GET` | `/api/v1/announcements` | Published public updates |
| `GET` | `/api/v1/documents/public` | Approved RAG source registry |
| `GET` | `/api/v1/learning/cards` | Trilingual learning flashcards |
| `GET` | `/api/v1/quizzes` | Published quizzes |
| `POST` | `/api/v1/quizzes/{id}/submit` | Grade quiz & award badge |
| `POST` | `/api/v1/simplify` | Plain-language simplification |
| `POST` | `/api/v1/translate` | EN / ML / KN translation adapter |
| `POST` | `/api/v1/feedback` | Anonymous module rating/feedback |
| `POST` | `/api/v1/contact` | Consent-gated safe inquiry |
| `POST` | `/api/v1/auth/login` | Admin JWT login |
| `GET` | `/api/v1/admin/analytics` | Aggregate RBAC analytics |
| `POST` | `/api/v1/admin/documents` | Ingest & chunk new document |
| `POST` | `/api/v1/admin/documents/upload` | Upload UTF-8 `.txt`/`.md` document |
| `PATCH` | `/api/v1/admin/documents/{id}/status` | Approve / archive document |
| `POST` | `/api/v1/admin/documents/reindex` | Re-index entire vector store |
| `POST` | `/api/v1/admin/announcements/{id}/review` | Draft/submit/approve/reject/archive workflow |
| `POST` | `/api/v1/admin/retention/purge` | Purge expired aggregate logs |

---

## Automated Tests

### Backend (`pytest`)
```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest -v
```
Tests cover health, EN/ML/KN grounded RAG, insufficient-evidence anti-fabrication, PII guardrail blocking (Aadhaar/OTP), all 4 myth verdicts, voice/TTS, simplify/translate, quizzes, feedback/contact consent, and RBAC approval workflows.

### Frontend (`typecheck`, `vitest`, `build`)
```powershell
cd frontend
npm run typecheck
npm test
npm run build
```

---

## Project Structure

```text
Census Mitra AI/
├── backend/
│   ├── alembic/                  # Database migrations
│   ├── app/
│   │   ├── agents/               # Multi-agent WorkflowOrchestrator
│   │   ├── api/                  # Public & RBAC Admin FastAPI routers
│   │   ├── core/                 # Config, DB, security, PII guardrails, rate limit
│   │   ├── services/             # RAG, vector store, LLM, speech, n8n adapters
│   │   ├── main.py               # FastAPI app & lifespan initialization
│   │   ├── models.py             # SQLAlchemy 2.0 schema
│   │   ├── schemas.py            # Pydantic v2 models
│   │   └── seed.py               # Clearly labelled DEMO seed dataset
│   ├── tests/                    # pytest integration suite
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/           # Layout, CitationList, FeedbackWidget, ConsentBanner
│   │   ├── context/              # Language, Accessibility, Auth providers
│   │   ├── i18n/                 # Complete EN / ML / KN dictionary
│   │   ├── lib/                  # API client, Web Speech TTS helper, client guardrail
│   │   └── pages/                # 10 public pages + Admin Portal
│   ├── Dockerfile
│   └── package.json
├── n8n/                          # Optional n8n workflow JSON
├── .env.example
├── docker-compose.yml
└── README.md
```
