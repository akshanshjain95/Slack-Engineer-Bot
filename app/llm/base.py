from abc import ABC, abstractmethod


class LLMClient(ABC):

    @abstractmethod
    def summarize_thread(self, thread_text: str) -> str:
        pass
