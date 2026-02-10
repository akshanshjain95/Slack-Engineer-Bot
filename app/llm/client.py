from app.llm.codex_cli import CodexCLIClient
from app.llm.ollama import OllamaClient

_llm = OllamaClient()


def get_llm():
    return _llm
