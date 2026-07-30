# AI Kubernetes Agent

On-demand Kubernetes troubleshooting with AI.

## Architecture

```text
Frontend → FastAPI Backend → Kubernetes Investigation → AI Agent → LLM → Diagnosis
```

## Project Structure

```text
ai-kubernetes-agent/
├── backend/          # FastAPI orchestrator
├── frontend/         # Next.js UI
├── docs/             # Documentation
├── prompts/          # AI prompt templates
├── docker-compose.yml
└── README.md
```

## Quick Start

### Prerequisites

- Docker and Docker Compose

### Run with Docker

```bash
docker compose up --build
```

Access:

- Frontend: http://localhost:3000
- Backend health: http://localhost:8000/health
- Investigate cluster: `POST http://localhost:8000/investigate`

### Local Development (without Docker)

**Backend:**

```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
uvicorn main:app --reload --port 8000
```

**Frontend:**

```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

## Environment Variables

**Backend** (`backend/.env`):

```env
OPENROUTER_API_KEY=your-insforge-openrouter-key
OPENROUTER_MODEL=openai/gpt-4o-mini
KUBECONFIG_PATH=
```

Copy your OpenRouter API key from the InsForge dashboard into `OPENROUTER_API_KEY`. Never commit secrets.

**Frontend** (`frontend/.env.local`):

```env
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
NEXT_PUBLIC_INSFORGE_BASE_URL=https://your-project.us-east.insforge.app
NEXT_PUBLIC_INSFORGE_ANON_KEY=your-insforge-anon-key
```

Copy your InsForge project URL and anon key from the InsForge dashboard. Run `docs/insforge-setup.sql` in InsForge if the `investigations` table does not exist.

## Current Scope

Foundation setup plus Kubernetes investigation, AI reasoning, and dashboard:

- FastAPI backend with `/health` and `POST /investigate` endpoints
- Kubernetes evidence collection via kubectl (pods, logs, events, deployments, network)
- AI diagnosis via OpenRouter (root cause, fix, confidence score)
- Next.js dashboard with InsForge authentication
- Realtime investigation progress via InsForge Realtime
- Investigation history stored in InsForge database
- Docker Compose for local development

## Dashboard Flow

```text
Login (InsForge)
    ↓
Dashboard
    ↓
Click Investigate Cluster
    ↓
Realtime progress updates
    ↓
Diagnosis displayed
    ↓
History saved to InsForge
```
