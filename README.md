# AgentOS — Autonomous AI Business Intelligence Operating System

> **Your AI Analytics Company — Running Live**

Upload an Excel sales file → 12 specialized AI agents wake up, analyze your data, generate Power BI-style dashboards, predict trends, explain WHY things happened, and deliver a live executive report.

---

## Quick Start (Windows 11)

### Prerequisites
- Python 3.12
- Node.js 20 LTS
- An Anthropic API key

### 1. Add your API key

Edit `backend/.env`:
```
ANTHROPIC_API_KEY=sk-ant-xxxxx
```

### 2. Backend setup

```powershell
cd C:\Users\maa\Desktop\AgentOS\backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 3. Frontend setup

```powershell
cd C:\Users\maa\Desktop\AgentOS\frontend
npm install
```

### 4. Run backend (terminal 1)

```powershell
cd C:\Users\maa\Desktop\AgentOS\backend
.\venv\Scripts\Activate.ps1
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 5. Run frontend (terminal 2)

```powershell
cd C:\Users\maa\Desktop\AgentOS\frontend
npm run dev
```

### 6. Open browser

```
http://localhost:3000
```

---

## How It Works

1. Click **Upload File** in the top navbar
2. Select your `.xlsx` or `.csv` sales file
3. Watch all 12 agents activate in the Live Agent Chat panel
4. Charts and KPI cards populate in real time as each agent completes
5. After ~30–60 seconds, receive your Executive Report
6. Use the **Copilot Agent** at the bottom to ask questions about your data

---

## The 12 Agents

| Agent | Role |
|-------|------|
| Supervisor | Orchestrates the entire workflow |
| Data Collector | Auto-detects schema and column types |
| Data Cleaner | Removes dupes, fixes nulls, quality score |
| SQL Agent | Runs aggregations (groupby, rankings, filters) |
| Statistical | MoM/YoY growth, margins, KPI computation |
| Forecasting | 3-month prediction with confidence bands |
| Insight AI | Claude API — explains WHY trends happened |
| Visualization | Builds all 5 chart configs |
| Recommendation | Claude API — 3-5 business actions with ROI |
| Executive | Claude API — final C-level report |
| Validation | Verifies outputs, stamps approval |
| Copilot | Q&A with full data context |

---

## Tech Stack

- **Backend**: FastAPI, Python 3.12, Anthropic SDK, Pandas, SQLite
- **Frontend**: Next.js 14, React 18, TailwindCSS, Framer Motion, Recharts, Zustand
- **Real-time**: Native WebSockets (FastAPI)
- **AI**: Claude claude-sonnet-4-5 (Insight, Recommendation, Executive, Copilot agents)

---

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/upload` | Upload Excel/CSV file |
| GET | `/api/workflow/status/{session_id}` | Workflow progress |
| GET | `/api/results/{session_id}` | Full results JSON |
| POST | `/api/copilot/chat` | Chat with Copilot Agent |
| WS | `/ws` | WebSocket live updates |

---

## Supported Excel Formats

The system auto-detects columns by name. Works best with files containing:
- A date column (Order Date, Date, Period, Month...)
- A revenue column (Sales, Revenue, Amount, Total...)
- Optional: Region, Category, Product, Profit, Customer columns

If columns can't be detected automatically, the system uses the first date and numeric columns as fallbacks.
