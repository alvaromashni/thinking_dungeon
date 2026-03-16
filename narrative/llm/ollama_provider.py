import httpx
from .base import LLMProvider


class OllamaProvider(LLMProvider):
    def __init__(self, model: str = "qwen2.5:7b", base_url: str = "http://localhost:11434"):
        self.model = model
        self.base_url = base_url

    async def generate(self, system: str, prompt: str) -> str:
        async with httpx.AsyncClient(timeout=60) as client:
            res = await client.post(f"{self.base_url}/api/generate", json={
                "model": self.model,
                "system": system,
                "prompt": prompt,
                "stream": False
            })
        data = res.json()
        return data.get("response", "")
