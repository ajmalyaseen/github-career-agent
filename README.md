# GitHub Career Agent

Starter project for mapping skills demonstrated in GitHub repositories to a target role. The FastAPI health endpoint and Streamlit status page work now; the agent, GitHub retrieval, code analysis, matching, scoring, and approval modules are placeholders.

## Setup

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), then run these commands from the project root:

```powershell
uv sync
uv run pytest
```

The project requires Python 3.12 or newer. uv manages the virtual environment and installs the versions in `uv.lock`. The exported `requirements.txt` lists runtime dependencies for environments that do not use uv.

## Run locally

Start the API:

```powershell
uv run uvicorn app.main:app --reload
```

In another terminal, start the frontend:

```powershell
uv run streamlit run frontend.py
```

Open [Streamlit](http://localhost:8501) or the [API docs](http://localhost:8000/docs). To use a different API URL, set `CAREER_AGENT_API_URL` before starting Streamlit.

No credentials are needed for the starter. `.env.example` records the optional token name for future GitHub integration; don't commit a populated `.env`.
