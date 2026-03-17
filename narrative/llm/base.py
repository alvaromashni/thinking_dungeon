from abc import ABC, abstractmethod
from typing import Callable, Optional


class LLMProvider(ABC):
    @abstractmethod
    async def generate(self, system: str, prompt: str,
                       on_token: Optional[Callable[[str], None]] = None) -> str:
        pass
