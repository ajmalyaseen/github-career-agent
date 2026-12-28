"""GitHub profile retrieval."""

from langchain_core.tools import tool

from .github_helpers import fetch_github_info, handle_github_errors


@tool
async def fetch_github_profile(username: str) -> dict:
    """Fetch public GitHub profile information for a username."""

    # Use a profile-specific message when GitHub returns 404.
    with handle_github_errors("GitHub user not found."):
        profile = await fetch_github_info(username=username)

    return {"profile": profile}
