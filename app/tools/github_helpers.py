"""Shared GitHub API helpers."""

import asyncio
from contextlib import contextmanager

import httpx
from langchain_core.tools import ToolException

from app.core.config import settings


@contextmanager
def handle_github_errors(not_found_message: str):
    """Translate GitHub request failures into errors for the agent middleware."""
    try:
        # Run the tool here so this helper can catch its HTTP errors.
        yield
    except httpx.HTTPStatusError as exc:
        if exc.response.status_code == 404:
            raise ToolException(not_found_message) from exc
        if exc.response.status_code in (403, 429):
            raise ToolException("GitHub API rate limit or access restriction.") from exc
        raise ToolException("GitHub API request failed.") from exc
    except httpx.RequestError as exc:
        raise ToolException("Unable to connect to GitHub.") from exc


async def fetch_readme(client, url):
    try:
        response = await client.get(
            url, headers={"Accept": "application/vnd.github.raw+json"}
        )
        response.raise_for_status()
    except httpx.HTTPError:
        # Keep the profile or repository details even if the README fails.
        return "README unavailable"
    return response.text[: settings.readme_max_chars]


async def fetch_github_info(username):
    """Fetch public GitHub profile information for a username."""

    url = f"{settings.github_base_url}/users/{username}"
    readme_url = f"{settings.github_base_url}/repos/{username}/{username}/readme"

    async with httpx.AsyncClient(
        headers=settings.github_headers, timeout=settings.github_timeout
    ) as client:
        # fetching profile info and readme concurrently
        main_response, readme = await asyncio.gather(
            client.get(url),
            fetch_readme(client, readme_url),
        )
        main_response.raise_for_status()

        data = main_response.json()

        return {
            "username": data.get("login"),
            "readme": readme,
            "url": data.get("url"),
            "html_url": data.get("html_url"),
            "starred_url": data.get("starred_url"),
            "name": data.get("name"),
            "company": data.get("company"),
            "blog": data.get("blog"),
            "location": data.get("location"),
            "email": data.get("email"),
            "bio": data.get("bio"),
            "public_repos": data.get("public_repos"),
            "created_at": data.get("created_at"),
            "updated_at": data.get("updated_at"),
        }


async def fetch_languages(client, url):
    try:
        response = await client.get(url)
        response.raise_for_status()
        return response.json()
    except (httpx.HTTPError, ValueError):
        return None
