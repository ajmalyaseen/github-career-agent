import asyncio
from unittest.mock import patch

import httpx

from app.tools.github_profile_tool import fetch_github_profile
from app.tools.github_repo_tool import fetch_all_github_repos


# Use local sample data so this test works without GitHub access.
def test_github_tools():
    async def get(client, url, **kwargs):
        data = {"login": "demo", "public_repos": 1}
        if url.endswith("/repos"):
            data = [{"name": "project"}]
        return httpx.Response(200, request=httpx.Request("GET", url), json=data)

    with patch.object(httpx.AsyncClient, "get", get):
        profile = asyncio.run(fetch_github_profile.ainvoke({"username": "demo"}))
        repos = asyncio.run(fetch_all_github_repos.ainvoke({"username": "demo"}))

    assert profile["profile"]["username"] == "demo"
    assert profile["profile"]["public_repos"] == 1
    assert repos[0]["name"] == "project"
