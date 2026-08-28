# Swarm Intelligence Framework for Cooperative LLMs

A complete college-level implementation of a cooperative multi-agent LLM system.

## Core workflow

```text
User Query
    |
    v
Query Processing
    |
    v
Task Distribution
    |
    +-------------------+
    |                   |
    v                   v
 Planner             Reasoner
    |                   |
    +---------+---------+
              |
              v
       Critic + Verifier
              |
              v
       Consensus Engine
              |
              v
       Final Synthesis
              |
              v
        Final Response
              |
              v
       User Feedback
              |
              v
        SQLite Analytics
```

## Agents

- **Planner**: decomposes the query into a structured plan.
- **Reasoner**: independently produces a solution.
- **Critic**: identifies weaknesses, omissions, contradictions, and unsupported claims.
- **Verifier**: evaluates correctness, completeness, consistency, and confidence.
- **Consensus Engine**: calculates transparent scores and prepares evidence for synthesis.
- **Final Synthesizer**: combines the strongest information into the final response.

## Technology stack

### Backend
- Python 3.10+
- FastAPI
- SQLAlchemy
- SQLite
- httpx
- Pydantic Settings
- Pandas / NumPy

### Frontend
- React
- Vite
- Recharts
- Axios

### LLM
The project uses an **OpenAI-compatible HTTP interface**. This means you can connect it to a hosted provider or a local server such as Ollama.

The application also has `MOCK_MODE=true`, which allows the entire project to run without an API key.

---

# 1. Project structure

```text
swarm-intelligence-llms/
├── backend/
│   ├── app/
│   │   ├── agents/
│   │   ├── routes/
│   │   ├── services/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── utils/
│   │   ├── config.py
│   │   ├── database.py
│   │   └── main.py
│   ├── tests/
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   ├── package.json
│   ├── vite.config.js
│   └── index.html
├── scripts/
│   ├── run_experiment.py
│   └── analyze_results.py
├── data/
├── docs/
├── .gitignore
├── setup.sh
└── README.md
```

---

# 2. Backend setup

From the project root:

```bash
cd backend

python3 -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt

cp .env.example .env
```

For Windows PowerShell:

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

---

# 3. Running without an LLM API

The easiest way to demonstrate the project is:

```env
MOCK_MODE=true
```

Then:

```bash
cd backend
source .venv/bin/activate
uvicorn app.main:app --reload --port 8000
```

Open:

```text
http://localhost:8000/docs
```

The database is created automatically.

---

# 4. Connecting a real LLM

Copy `.env.example` to `.env` and set:

```env
MOCK_MODE=false
LLM_BASE_URL=https://your-openai-compatible-provider.example/v1
LLM_API_KEY=your_key
LLM_MODEL=your_model
```

The provider must expose an OpenAI-compatible endpoint:

```text
POST {LLM_BASE_URL}/chat/completions
```

For a local Ollama-compatible setup, a typical configuration is:

```env
MOCK_MODE=false
LLM_BASE_URL=http://localhost:11434/v1
LLM_API_KEY=ollama
LLM_MODEL=llama3.2
```

Make sure the model is available locally before starting the backend.

---

# 5. Frontend setup

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the URL printed by Vite, normally:

```text
http://localhost:5173
```

---

# 6. Example queries

Try:

```text
What are the advantages and disadvantages of cloud computing?
```

```text
Explain supervised and unsupervised learning.
```

```text
What is the role of Big Data in healthcare?
```

```text
Explain how blockchain works.
```

```text
What are the ethical challenges associated with artificial intelligence?
```

---

# 7. API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Health check |
| POST | `/api/query` | Execute complete swarm |\n| POST | `/api/baseline` | Execute one general-purpose LLM call for experiments |
| GET | `/api/query/{id}` | Get a query result |
| GET | `/api/history` | Query history |
| POST | `/api/feedback` | Store user feedback |
| GET | `/api/analytics` | Dashboard analytics |

Swagger documentation:

```text
http://localhost:8000/docs
```

---

# 8. Consensus calculation

Each evaluated agent receives:

```text
Correctness   30%
Relevance     20%
Completeness  20%
Consistency   15%
Clarity       15%
```

So:

```text
overall =
0.30 * correctness
+ 0.20 * relevance
+ 0.20 * completeness
+ 0.15 * consistency
+ 0.15 * clarity
```

The final consensus score also considers the verifier confidence.

This is intentionally transparent so it can be explained during a viva.

---

# 9. Data science component

Every run stores:

- query
- query category
- agent
- response
- response time
- correctness
- relevance
- completeness
- consistency
- clarity
- overall score
- consensus score
- user feedback
- timestamp

The analytics dashboard calculates:

- average response time
- average agent score
- average consensus score
- feedback ratio
- agent comparison
- query category distribution
- performance over time

---

# 10. Experiments

Start the backend first.

Then:

```bash
python scripts/run_experiment.py
```

This runs a separate single-LLM baseline call and the complete multi-agent workflow, then writes:

```text
data/experiment_results.csv
```

Then:

```bash
python scripts/analyze_results.py
```

This creates CSV summaries and PNG charts in:

```text
data/analysis/
```

When `MOCK_MODE=true`, the experiment is deterministic and requires no API key.

---

# 11. Tests

From the project root:

```bash
cd backend
source .venv/bin/activate
pytest -q
```

---

# 12. Important academic limitation

This project does not claim that the LLM is being fine-tuned by feedback.

The feedback module performs:

- performance monitoring
- metric collection
- optional adaptive consensus weighting

Actual model fine-tuning would require a separate training pipeline and dataset.

---

# 13. Suggested viva explanation

The key difference from a normal chatbot is:

```text
Normal chatbot:
Query -> LLM -> Answer

This project:
Query
 -> multiple specialized agents
 -> independent reasoning
 -> critique
 -> verification
 -> numerical evaluation
 -> consensus
 -> final synthesis
 -> feedback and analytics
```

The important contribution is therefore the **cooperative decision pipeline**, not merely calling an LLM multiple times.
