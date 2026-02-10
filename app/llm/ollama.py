import json
import re

import requests
from app.llm.base import LLMClient


class OllamaClient(LLMClient):

    def pick_files(self, file_list: str, thread_text: str) -> list:
        prompt = f"""
You are a JSON generator.

Your ONLY job is to output a JSON array of file paths.

No explanation.
No markdown.
No commentary.
No prose.

If unsure, output [].

START_JSON
Repo files:
{file_list}

Slack thread:
{thread_text}
END_JSON

Respond ONLY with JSON array.
"""

        resp = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "llama3",
                "prompt": prompt,
                "stream": False,
                "system": "You are a code analysis engine. You ONLY return raw JSON.",
                "context": [],
            },
            timeout=120
        )

        print("resp: ", resp.json())
        raw = resp.json()["response"]
        match = re.search(r"\[[\s\S]*\]", raw)

        if not match:
            raise Exception(f"No JSON array found in LLM output:\n{raw}")

        return json.loads(match.group())

    def summarize_thread(self, thread_text: str) -> str:
        prompt = f"""
You are an engineering assistant.

Summarize this Slack thread:

Thread:
{thread_text}
"""

        resp = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "llama3",
                "prompt": prompt,
                "stream": False,
                "system": "You are an engineering assistant.",
                "context": [],
            },
            timeout=120
        )

        resp.raise_for_status()

        return resp.json()["response"]
