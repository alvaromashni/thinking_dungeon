import os
from .base import LLMProvider
from .ollama_provider import OllamaProvider
from .remote_provider import RemoteProvider


def create_llm_provider() -> LLMProvider:
    mode = os.getenv("LLM_MODE", "local")

    if mode == "local":
        return OllamaProvider(
            model=os.getenv("OLLAMA_MODEL", "qwen2.5:7b"),
            base_url=os.getenv("OLLAMA_URL", "http://localhost:11434")
        )

    api_key = os.getenv("LLM_API_KEY")
    if not api_key:
        raise EnvironmentError("LLM_MODE=remote mas LLM_API_KEY não está definida no .env")

    return RemoteProvider(
        provider=os.getenv("LLM_PROVIDER", "claude"),
        api_key=api_key,
        model=os.getenv("LLM_MODEL") or None
    )
