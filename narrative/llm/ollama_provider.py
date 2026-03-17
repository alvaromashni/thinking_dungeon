import json
import httpx
from typing import Callable, Optional
from .base import LLMProvider


class OllamaProvider(LLMProvider):
    def __init__(self, model: str = "qwen2.5:7b", base_url: str = "http://localhost:11434"):
        self.model = model
        self.base_url = base_url

    async def generate(self, system: str, prompt: str,
                       on_token: Optional[Callable[[str], None]] = None) -> str:
        async with httpx.AsyncClient(timeout=300) as client:
            async with client.stream("POST", f"{self.base_url}/api/generate", json={
                "model": self.model,
                "system": system,
                "prompt": prompt,
                "stream": True
            }) as res:
                full_response = ""
                async for line in res.aiter_lines():
                    if not line:
                        continue
                    data = json.loads(line)
                    token = data.get("response", "")
                    if token:
                        full_response += token
                        if on_token:
                            on_token(token)
                    if data.get("done"):
                        break
        return full_response
