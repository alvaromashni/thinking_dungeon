import httpx
from .base import LLMProvider

PROVIDERS = {
    "claude": {
        "url": "https://api.anthropic.com/v1/messages",
        "headers": lambda key: {
            "x-api-key": key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json"
        },
        "body": lambda system, prompt, model: {
            "model": model or "claude-haiku-4-5-20251001",
            "max_tokens": 512,
            "system": system,
            "messages": [{"role": "user", "content": prompt}]
        },
        "parse": lambda r: r["content"][0]["text"]
    },
    "openai": {
        "url": "https://api.openai.com/v1/chat/completions",
        "headers": lambda key: {
            "Authorization": f"Bearer {key}",
            "content-type": "application/json"
        },
        "body": lambda system, prompt, model: {
            "model": model or "gpt-4o-mini",
            "max_tokens": 512,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": prompt}
            ]
        },
        "parse": lambda r: r["choices"][0]["message"]["content"]
    },
    "gemini": {
        "url": "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
        "headers": lambda key: {
            "content-type": "application/json",
            "x-goog-api-key": key
        },
        "body": lambda system, prompt, model: {
            "system_instruction": {"parts": [{"text": system}]},
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"maxOutputTokens": 512}
        },
        "parse": lambda r: r["candidates"][0]["content"]["parts"][0]["text"]
    }
}


class RemoteProvider(LLMProvider):
    def __init__(self, provider: str, api_key: str, model: str = None):
        if provider not in PROVIDERS:
            raise ValueError(f"Provider '{provider}' não suportado. Use: {list(PROVIDERS.keys())}")
        self.provider_name = provider
        self.config = PROVIDERS[provider]
        self.api_key = api_key
        self.model = model or self._default_model(provider)

    def _default_model(self, provider: str) -> str:
        defaults = {
            "claude": "claude-haiku-4-5-20251001",
            "openai": "gpt-4o-mini",
            "gemini": "gemini-2.0-flash"
        }
        return defaults[provider]

    async def generate(self, system: str, prompt: str, on_token=None) -> str:
        url = self.config["url"]
        if "{model}" in url:
            url = url.format(model=self.model)

        async with httpx.AsyncClient(timeout=30) as client:
            res = await client.post(
                url,
                headers=self.config["headers"](self.api_key),
                json=self.config["body"](system, prompt, self.model)
            )

        if res.status_code != 200:
            raise RuntimeError(f"Erro na API ({self.provider_name}): {res.status_code} - {res.text}")

        return self.config["parse"](res.json())
