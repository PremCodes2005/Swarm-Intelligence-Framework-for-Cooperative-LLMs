from abc import ABC, abstractmethod


class BaseAgent(ABC):
    name: str = "base"

    @abstractmethod
    async def run(self, query: str, context: dict | None = None) -> str:
        raise NotImplementedError
