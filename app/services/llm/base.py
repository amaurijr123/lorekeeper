from abc import ABC, abstractmethod
from typing import Any, Optional
from app.schemas import AdventureData, LlmResponse

class LLMProvider(ABC):
    @abstractmethod
    def generate_adventure(self, system: str, prompt: str) -> LlmResponse:
        """
        Generates adventure content based on the prompt.
        Must return a validated LlmResponse (guide_md + data_json).
        """
        pass
