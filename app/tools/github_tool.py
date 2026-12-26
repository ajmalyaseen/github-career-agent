"""GitHub profile and repository retrieval."""

import requests
from langchain.tools import tool


def fetch_github_profile(username):
    """Fetch public GitHub profile information for a username."""
    url = f"https://api.github.com/users/{username}"

    response=requests.get(
        url=url,
        timeout=10
    )

    response.raise_for_status()
    data=response.json()
    return {
        "login": data["login"],
        "url": data["url"],
        "html_url": data["html_url"],
        "starred_url": data["starred_url"],
        "name": data["name"],
        "company": data["company"],
        "blog": "www.ajmalyaseen.online",
        "location": data["location"],
        "email": data["email"],
        "bio": data["bio"],
        "public_repos": data["public_repos"],
        "created_at": data["created_at"],
        "updated_at": data["updated_at"]
}

def fetch_github_repos(username):
    """fetch public github repos information for a username"""

    url = f"https://api.github.com/users/{username}"

    response=requests.get(url=url,
                          params={
                                  "per_page": 100, "page": 2
                          })
    response.raise_for_status()
    data=response.json()

    return[
        {
    "name": repo["name"],
    "main_language": repo["language"],
    "languages_url": repo["languages_url"],
    "description": repo["description"],
    "url": repo["html_url"]
} for repo in data ]


@tool
def fetch_github(username:str)->dict:
    """Fetch public GitHub profile information for a username."""
    profile=fetch_github_profile(username=username)
    repos=fetch_github_repos(username=username)

    return{
        "profile":profile,
        "repos":repos
    }
