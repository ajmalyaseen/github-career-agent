# GitHub Career Agent

A **LangChain agent** that helps developers choose which GitHub projects to showcase and improve how they present their work. It calls three async GitHub tools to check public profiles, repository metadata, languages, and READMEs before making recommendations.

**[Try the live app](https://app-8331ebf25cffa681.up.railway.app/)** ? [Agent code](app/agent.py) ? [GitHub tools](app/tools) ? [Tests and evaluations](tests)

**Try a two-turn review** with your own GitHub username.

> Which two repositories from my GitHub profile @octocat would you highlight for a backend role? Explain what evidence you used.
>
> Look at the first project's README. What should I add so a recruiter can understand it faster?

## How the agent works

The first question needs a broad comparison. The follow-up needs evidence from one repository. The model chooses which tools to call at each step, using the conversation to resolve references like ?the first project.?

| LangChain tool | What it retrieves | Implementation |
| --- | --- | --- |
| `fetch_github_profile` | Public bio, profile README, and account statistics | [Profile tool](app/tools/github_profile_tool.py) |
| `fetch_all_github_repos` | Public repository names, descriptions, and primary languages across GitHub API pages | [Repository tools](app/tools/github_repo_tool.py) |
| `get_repo_details` | Repository metadata, language breakdown, and README. The last two requests run concurrently with `asyncio.gather`. | [Repository details](app/tools/github_repo_tool.py) |

A language breakdown can show which languages a project uses. It cannot establish code quality or test coverage. The [system prompt](app/agent.py) asks the agent to separate verified observations from suggestions and flag missing evidence.

## Engineering decisions

- **Conversation memory.** LangGraph checkpoints resume each thread in SQLite. Summarization limits the context sent to the model. A [separate transcript](app/core/messages.py) keeps the original messages available to the UI.
- **Failure handling.** LangChain middleware retries eligible model failures with configured fallback models. [GitHub helpers](app/tools/github_helpers.py) let a repository review continue when a README is unavailable.
- **API and UI.** [FastAPI](app/api/routes.py) uses signed sessions, input validation, and per-IP rate limits. [Streamlit](frontend.py) sends the session cookie with each request so the browser can reload history.

## What the tests check

[Offline API tests](tests/test_api.py) simulate model timeouts, rate limits, and database failures. [Tool tests](tests/test_tool.py) use sample GitHub responses. The optional [live Groq evaluation](tests/test_name_recall.py) checks whether the agent recalls a name without inventing a surname, declines unrelated prompts, and answers a GitHub question.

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
