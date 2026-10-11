from __future__ import annotations

import httpx

from app.config import get_settings


class ProviderError(RuntimeError):
    pass


class ModelProvider:
    def __init__(self) -> None:
        self.settings = get_settings()

    def _headers(self) -> dict[str, str]:
        if not self.settings.model_api_key:
            raise ProviderError("MODEL_API_KEY is not configured")
        return {
            "Authorization": f"Bearer {self.settings.model_api_key}",
            "Content-Type": "application/json",
        }

    async def embed(self, texts: list[str]) -> list[list[float]]:
        url = f"{self.settings.model_base_url.rstrip('/')}/embeddings"
        payload = {"model": self.settings.embedding_model, "input": texts}
        async with httpx.AsyncClient(timeout=60) as client:
            response = await client.post(url, headers=self._headers(), json=payload)
        if response.is_error:
            raise ProviderError(f"Embedding provider returned {response.status_code}")
        data = response.json().get("data", [])
        vectors = [item["embedding"] for item in sorted(data, key=lambda x: x.get("index", 0))]
        if len(vectors) != len(texts):
            raise ProviderError("Embedding provider returned an unexpected result count")
        expected = self.settings.embedding_dimension
        if any(len(vector) != expected for vector in vectors):
            raise ProviderError(
                f"Embedding dimension mismatch; expected {expected}"
            )
        return vectors

    async def chat(self, system: str, user: str) -> str:
        url = f"{self.settings.model_base_url.rstrip('/')}/chat/completions"
        payload = {
            "model": self.settings.chat_model,
            "temperature": 0.1,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        }
        async with httpx.AsyncClient(timeout=90) as client:
            response = await client.post(url, headers=self._headers(), json=payload)
        if response.is_error:
            raise ProviderError(f"Chat provider returned {response.status_code}")
        choices = response.json().get("choices", [])
        if not choices:
            raise ProviderError("Chat provider returned no completion")
        content = choices[0].get("message", {}).get("content", "")
        if not isinstance(content, str) or not content.strip():
            raise ProviderError("Chat provider returned an empty completion")
        return content.strip()
