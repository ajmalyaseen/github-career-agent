from fastapi.testclient import TestClient

from app.main import app


def test_health_endpoint():
    response = TestClient(app).get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


# Simulate service failures using a temporary database.
def test_chat_errors(tmp_path, monkeypatch):
    import sqlite3
    from unittest.mock import AsyncMock

    import groq
    import httpx

    from app.core.config import settings

    monkeypatch.setattr(settings, "checkpoint_db", str(tmp_path / "chat.db"))
    request = httpx.Request("POST", "https://example.com")
    limit = httpx.Response(429, request=request)
    errors = [
        (groq.APITimeoutError(request), 504),
        (groq.RateLimitError("private", response=limit, body=None), 429),
        (groq.APIConnectionError(request=request), 503),
        (sqlite3.OperationalError("private"), 503),
    ]

    with TestClient(app, base_url="https://testserver") as client:
        invoke = AsyncMock()
        monkeypatch.setattr(app.state.agent, "ainvoke", invoke)
        for error, status in errors:
            invoke.side_effect = error
            response = client.post("/chat", json={"content": "hello"})
            assert response.status_code == status
            assert response.json()["detail"]
            assert "private" not in response.text
        history = client.get("/chat_history").json()
        assert history == [{"role": "user", "content": "hello"}] * len(errors)


def test_chat_rate_limit(tmp_path, monkeypatch):
    from types import SimpleNamespace
    from unittest.mock import AsyncMock

    from app.core.config import settings

    monkeypatch.setattr(settings, "checkpoint_db", str(tmp_path / "limit.db"))
    monkeypatch.setattr(settings, "chat_requests_per_minute", 1)
    with TestClient(app, base_url="https://testserver") as client:
        invoke = AsyncMock(return_value={"messages": [SimpleNamespace(text="ok")]})
        monkeypatch.setattr(app.state.agent, "ainvoke", invoke)
        assert client.post("/chat", json={"content": "hi"}).status_code == 200
        blocked = client.post("/chat", json={"content": "again"})
        assert blocked.status_code == 429
        assert 1 <= int(blocked.headers["Retry-After"]) <= 60
        assert len(client.get("/chat_history").json()) == 2
        invoke.assert_awaited_once()
