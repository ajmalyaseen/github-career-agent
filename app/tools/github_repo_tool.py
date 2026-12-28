"""GitHub repository retrieval."""

import asyncio

import httpx
from langchain_core.tools import tool

from app.core.config import settings

from .github_helpers import fetch_languages, fetch_readme, handle_github_errors


@tool
async def fetch_all_github_repos(username: str) -> list[dict]:
    """Fetch all public GitHub repositories for a username."""

    with handle_github_errors("GitHub user not found."):
        repositories = []
        async with httpx.AsyncClient(
            headers=settings.github_headers,
            timeout=settings.github_timeout,
        ) as client:
            page = 1

            while True:
                response = await client.get(
                    f"{settings.github_base_url}/users/{username}/repos",
                    params={"per_page": settings.repos_per_page, "page": page},
                )
                response.raise_for_status()

                data = response.json()

                repositories.extend(
                    [
                        {
                            "name": repo.get("name"),
                            "main_language": repo.get("language"),
                            "description": repo.get("description"),
                            "url": repo.get("html_url"),
                        }
                        for repo in data
                    ]
                )

                # A short page means GitHub has sent the last repositories.
                if len(data) < settings.repos_per_page:
                    break

                page += 1

    return repositories


@tool
async def get_repo_details(username: str, repo_name: str) -> dict:
    """Get details, languages and README of a public GitHub repository."""

    url = f"{settings.github_base_url}/repos/{username}/{repo_name}"
    with handle_github_errors("GitHub user repo not found."):
        async with httpx.AsyncClient(
            headers=settings.github_headers,
            timeout=settings.github_timeout,
        ) as client:
            # Fetch repository metadata
            response = await client.get(url)
            response.raise_for_status()
            repo = response.json()

            # Fetch languages and README concurrently
            languages_url = repo.get("languages_url") or f"{url}/languages"
            languages, readme = await asyncio.gather(
                fetch_languages(client, languages_url),
                fetch_readme(client, f"{url}/readme"),
            )

    return {
        "name": repo.get("name"),
        "description": repo.get("description"),
        "languages": languages,
        "stars": repo.get("stargazers_count"),
        "forks": repo.get("forks_count"),
        "url": repo.get("html_url"),
        "readme": readme,
    }
