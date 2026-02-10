from google import genai
from app.llm.base import LLMClient
from app.config import GEMINI_API_KEY

client = genai.Client(api_key=GEMINI_API_KEY)


class GeminiClient(LLMClient):

    def summarize_thread(self, thread_text: str) -> str:
        prompt = f"""
You are an engineering assistant.

Summarize this Slack thread into:

Context:
Key Points:
Decisions:
Action Items:

Thread:
{thread_text}
"""

        response = client.models.generate_content(
            model="models/gemini-pro-latest",
            contents=prompt,
        )

        return response.text
