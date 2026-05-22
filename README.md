# 🤖 AgentOS — Autonomous AI Business Intelligence OS

> **Upload an Excel file → Watch 12 AI agents analyze your data live → Get a full executive report in 60 seconds.**

<div align="center">

### 🚀 [Live Demo → agent-os-rose.vercel.app](https://agent-os-rose.vercel.app)

![Next.js](https://img.shields.io/badge/Next.js_14-black?style=for-the-badge&logo=next.js)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![Python](https://img.shields.io/badge/Python_3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Anthropic](https://img.shields.io/badge/Claude_AI-D97757?style=for-the-badge&logo=anthropic&logoColor=white)
![Vercel](https://img.shields.io/badge/Vercel-black?style=for-the-badge&logo=vercel)
![Render](https://img.shields.io/badge/Render-46E3B7?style=for-the-badge&logo=render&logoColor=black)

</div>

---

## What It Does

AgentOS is a full-stack autonomous AI system where **12 specialized AI agents** collaborate in real time to analyze business sales data — like having an entire analytics team work on your data in under a minute.

| What you do | What AgentOS does |
|-------------|-------------------|
| Upload any `.xlsx` or `.csv` sales file | 12 agents wake up and start processing |
| Watch the Live Agent Chat panel | See every agent thinking, delegating, reporting |
| Wait ~60 seconds | Get KPI cards, 5 charts, AI insights, forecasts |
| Ask follow-up questions | Copilot Agent answers with full data context |

---

## The 12 AI Agents

Each agent is a real Python class with its own logic, broadcasting live messages via WebSocket:

| # | Agent | What it does |
|---|-------|-------------|
| 1 | **Supervisor** | Orchestrates the pipeline, delegates tasks |
| 2 | **Data Collector** | Auto-detects schema — finds date, revenue, region, category columns |
| 3 | **Data Cleaner** | Removes duplicates, fixes nulls, reports quality score |
| 4 | **SQL Agent** | Runs Pandas aggregations — groupby, rankings, regional splits |
| 5 | **Statistical** | Computes MoM/YoY growth, profit margins, trend analysis |
| 6 | **Forecasting** | Predicts next 3 months using linear regression + seasonal decomposition |
| 7 | **Insight AI** | Calls Claude API — explains WHY trends happened with real numbers |
| 8 | **Visualization** | Builds 5 chart configs: trend, regional, donut, forecast, top products |
| 9 | **Recommendation** | Calls Claude API — 3-5 business actions with expected ROI % |
| 10 | **Executive** | Calls Claude API — writes board-ready executive report |
| 11 | **Validation** | Verifies mathematical accuracy, stamps final output |
| 12 | **Copilot** | Live Q&A — ask anything about your data after analysis |

---

## Tech Stack

### Frontend
- **Next.js 14** (App Router) + **React 18** + **TypeScript**
- **TailwindCSS** — dark glassmorphism UI
- **Framer Motion** — all state change animations
- **Recharts** — 5 live dashboard charts
- **Zustand** — global state for all 12 agents
- **WebSocket** — real-time agent message streaming

### Backend
- **FastAPI** + **Python 3.12**
- **Anthropic Claude API** (`claude-sonnet-4-5`) — Insight, Recommendation, Executive, Copilot agents
- **LangGraph** — agent workflow orchestration
- **Pandas** + **NumPy** + **SciPy** — data processing and forecasting
- **SQLite** + **SQLAlchemy** — sessions, messages, results persistence
- **WebSockets** — live broadcast to all connected clients

### Infrastructure
- **Frontend** → Vercel (auto-deploy from GitHub)
- **Backend** → Render (Python web service)

---

## Architecture

```
User uploads Excel/CSV
        ↓
 FastAPI /api/upload
        ↓
 Background workflow starts
        ↓
[Supervisor] → [Data Collector] → [Data Cleaner] → [SQL Agent]
     → [Statistical] → [Forecasting] → [Insight AI (Claude)]
          → [Visualization] → [Recommendation (Claude)]
               → [Executive Report (Claude)] → [Validation]
                         ↓
              WebSocket broadcasts every step live
                         ↓
              Dashboard fully populated
                         ↓
              Copilot Agent unlocked for Q&A
```

---

## Run Locally

### Prerequisites
- Python 3.12, Node.js 20, Anthropic API key

### Backend
```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Add your API key to backend/.env
# ANTHROPIC_API_KEY=sk-ant-...

uvicorn main:app --reload --port 8000
```

### Frontend
```powershell
cd frontend
npm install
npm run dev
```

Open **http://localhost:3000**

---

## Project Structure

```
AgentOS/
├── backend/
│   ├── main.py                    # FastAPI app + WebSocket endpoint
│   ├── app/
│   │   ├── agents/                # All 12 agent classes
│   │   │   ├── base_agent.py      # BaseAgent with Claude API + WS broadcasting
│   │   │   ├── supervisor_agent.py
│   │   │   ├── insight_agent.py   # Claude API → WHY explanations
│   │   │   ├── recommendation_agent.py  # Claude API → business actions
│   │   │   ├── executive_agent.py # Claude API → executive report
│   │   │   ├── copilot_agent.py   # Claude API → Q&A with full context
│   │   │   └── ...9 more agents
│   │   ├── workflows/
│   │   │   └── orchestrator.py    # LangGraph pipeline runner
│   │   ├── api/                   # Upload, workflow, results, copilot endpoints
│   │   ├── websocket/
│   │   │   └── manager.py         # Broadcast manager for live updates
│   │   └── database.py            # SQLite schema
└── frontend/
    ├── src/
    │   ├── app/dashboard/         # Main dashboard page
    │   ├── components/
    │   │   ├── agents/            # AgentChatPanel, AgentMessage
    │   │   ├── dashboard/         # KPICards, Charts, Insights, ExecutiveReport
    │   │   ├── layout/            # Navbar, LeftSidebar, RightPanel
    │   │   └── copilot/           # CopilotChat
    │   ├── store/useAgentStore.ts  # Zustand store
    │   └── hooks/useWebSocket.ts  # Auto-reconnecting WS hook
```

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/upload` | Upload Excel/CSV, triggers agent pipeline |
| `GET` | `/api/results/{session_id}` | Full dashboard data |
| `GET` | `/api/workflow/status/{session_id}` | Live pipeline progress |
| `POST` | `/api/copilot/chat` | Chat with Copilot Agent |
| `WS` | `/ws` | WebSocket — live agent messages |

---

<div align="center">
Built with FastAPI · Next.js · Anthropic Claude · WebSockets
</div>
