from __future__ import annotations

import base64

import httpx

from app.config import get_settings


class GitHubImportError(RuntimeError):
    pass


class GitHubClient:
    def __init__(self) -> None:
        self.settings = get_settings()

    def _headers(self) -> dict[str, str]:
        headers = {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        }
        if self.settings.github_token:
            headers["Authorization"] = f"Bearer {self.settings.github_token}"
        return headers

    async def fetch_file(self, owner: str, repo: str, path: str, ref: str) -> tuple[str, str]:
        url = f"{self.settings.github_api_url.rstrip('/')}/repos/{owner}/{repo}/contents/{path}"
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.get(
                url, headers=self._headers(), params={"ref": ref}, follow_redirects=True
            )
        if response.is_error:
            raise GitHubImportError(f"GitHub file request failed with {response.status_code}")
        payload = response.json()
        if payload.get("type") != "file" or payload.get("encoding") != "base64":
            raise GitHubImportError("Requested GitHub path is not a file")
        content = base64.b64decode(payload["content"]).decode("utf-8")
        return content, payload.get("html_url") or ""

    async def fetch_issue(self, owner: str, repo: str, number: int) -> tuple[str, str]:
        url = f"{self.settings.github_api_url.rstrip('/')}/repos/{owner}/{repo}/issues/{number}"
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.get(url, headers=self._headers())
        if response.is_error:
            raise GitHubImportError(f"GitHub issue request failed with {response.status_code}")
        payload = response.json()
        title = payload.get("title", "")
        body = payload.get("body") or ""
        return f"# {title}\n\n{body}".strip(), payload.get("html_url") or ""
