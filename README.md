# GitHub Career Agent

Chat about public GitHub profiles, repositories, languages, and READMEs. The Streamlit chat UI connects to a FastAPI backend that uses Groq and saves conversations in SQLite.

**[Open the live chat on Railway](https://app-8331ebf25cffa681.up.railway.app/)**

[![GitHub Career Agent answering a question about profile and repository reviews](docs/chat-demo.png)](https://app-8331ebf25cffa681.up.railway.app/)

## 1. Configure the app

Run the commands below in PowerShell from the project root. Both Docker and local development use the same `.env` file.

```powershell
if (!(Test-Path .env)) { Copy-Item .env.example .env }
```

Open `.env` and fill in the following values.

| Variable | What to enter |
| --- | --- |
| `GROQ_API_KEY` | Your [Groq API key](https://console.groq.com/keys) for model replies |
| `SESSION_SECRET` | A random secret of at least 32 characters, used to sign chat cookies |
| `GITHUB_TOKEN` | Leave blank. Public GitHub requests currently use anonymous access. |

To generate a session secret in PowerShell, run this once and paste the output into `.env`.

```powershell
$bytes = New-Object byte[] 32
$rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
$rng.GetBytes($bytes)
$rng.Dispose()
[Convert]::ToBase64String($bytes)
```

Keep the same secret across restarts so existing cookies remain valid. Keep `SESSION_HTTPS_ONLY=false` for local HTTP.

## 2. Start the app

Choose one method. Both use ports 8000 and 8501.

### Docker Desktop

Start Docker Desktop with Linux containers enabled, then run:

```powershell
docker compose up --build
```

Compose starts the API first. Once its health check passes, Streamlit starts using the same image. Stop both services with `docker compose down`. The `chat-data` volume keeps the SQLite database between runs.

### Python and uv

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and use Python 3.12 or newer. In the first terminal, run:

```powershell
uv sync --locked
uv run dev.py
```

In a second terminal in the same folder, run:

```powershell
uv run streamlit run frontend.py
```

## 3. Try a chat

Open [Streamlit](http://localhost:8501) and ask "Review octocat's GitHub profile." Refresh the page to check that your messages return. **New chat** starts a separate thread and keeps the previous transcript in SQLite.

You can also use [Swagger UI](http://localhost:8000/docs) or run `uv run cli.py` for terminal chat.

### API

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/health` | Check that the API is running |
| POST | `/chat` | Send a question with 1 to 2,000 characters |
| GET | `/chat_history` | Read messages for the current session in order |
| POST | `/chat/new` | Start a fresh conversation |

Try a question and read the history using the same signed session cookie.

```powershell
Invoke-RestMethod http://localhost:8000/chat -Method Post -ContentType application/json -Body '{"content":"What is a GitHub pull request?"}' -SessionVariable chat
Invoke-RestMethod http://localhost:8000/chat_history -WebSession $chat
```

## Settings and troubleshooting

### Single-service hosting

Build the Dockerfile and run its default command on port 8000. Set
`SERVE_FRONTEND=true`, `SESSION_HTTPS_ONLY=true`, `SESSION_SECRET`, and
`GROQ_API_KEY` in the host's environment. Keep secrets out of Git.
Use one instance with HTTPS and WebSocket support. Mount writable persistent
storage at `/data` to retain SQLite history. The UI opens at `/`, and the
health check is `/health`. Leave `SERVE_FRONTEND` unset for local Compose.

### Troubleshooting

- If chat history disappears, use the same browser and hostname throughout. Switching between `localhost` and `127.0.0.1` changes which cookies the browser sends.
- Local runs use `agent_checkpoints.sqlite3`. Docker uses a separate database at `/data/agent_checkpoints.sqlite3` inside the API container.
- The default limit is 10 chat requests per IP in 60 seconds. A 429 response from the local limiter includes a `Retry-After` header in seconds.
- For HTTPS set `SESSION_HTTPS_ONLY=true`. Keep the UI and API on the same site. Set `CAREER_AGENT_API_URL` in the Streamlit process to the browser-accessible API URL and `FRONTEND_ORIGINS` on the backend to a JSON list of allowed UI origins.
- Restart the services after changing environment settings.

## Tests

Run `uv run pytest` for offline tests. The optional live evaluation calls Groq and uses a temporary database.

```powershell
$env:RUN_AGENT_EVALS = "1"
uv run pytest tests/test_name_recall.py -q
Remove-Item Env:RUN_AGENT_EVALS
```
