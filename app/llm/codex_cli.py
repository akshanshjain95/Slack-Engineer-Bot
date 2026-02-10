import subprocess
import json
import re
from app.llm.base import LLMClient


class CodexCLIClient(LLMClient):

    def _run(self, prompt: str) -> str:
        result = subprocess.check_output(
            ["codex", "exec", prompt],
            stderr=subprocess.STDOUT,
        )
        return result.decode()

    def pick_dirs(self, dirs, thread_text):
        prompt = f"""
Return ONLY JSON array of relevant directories.

Directories:
{dirs}

Slack thread:
{thread_text}
"""

        out = self._run(prompt)
        return self._extract_json_array(out)

    def pick_files(self, files, thread_text):
        prompt = f"""
Return ONLY JSON array of relevant files.

Files:
{files}

Slack thread:
{thread_text}
"""

        out = self._run(prompt)
        return self._extract_json_array(out)

    def generate_patch(self, file_content, thread_text):
        prompt = f"""
Return unified diff ONLY.

File:
{file_content}

Slack:
{thread_text}
"""

        return self._run(prompt)

    def _extract_json_array(self, text):
        match = re.search(r"\[[\s\S]*\]", text)
        return json.loads(match.group()) if match else []
