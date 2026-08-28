import asyncio
import json
import re
from typing import Any

import httpx

from app.config import get_settings

settings = get_settings()


class LLMError(RuntimeError):
    pass


class LLMClient:
    def __init__(self):
        self.base_url = settings.llm_base_url.rstrip("/")
        self.api_key = settings.llm_api_key
        self.model = settings.llm_model
        self.timeout = settings.request_timeout
        self.max_retries = settings.max_retries

    async def chat(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.2,
        json_mode: bool = False,
    ) -> str:
        if settings.mock_mode:
            return self._mock_response(system_prompt, user_prompt, json_mode)

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        payload: dict[str, Any] = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": temperature,
        }

        if json_mode:
            payload["response_format"] = {"type": "json_object"}

        last_error = None

        for attempt in range(self.max_retries + 1):
            try:
                async with httpx.AsyncClient(timeout=self.timeout) as client:
                    response = await client.post(
                        f"{self.base_url}/chat/completions",
                        headers=headers,
                        json=payload,
                    )
                    response.raise_for_status()
                    data = response.json()
                    content = data["choices"][0]["message"]["content"]

                    if not content:
                        raise LLMError("LLM returned an empty response.")

                    return content

            except Exception as exc:
                last_error = exc
                if attempt < self.max_retries:
                    await asyncio.sleep(1.0 * (attempt + 1))

        raise LLMError(f"LLM request failed after retries: {last_error}")

    def _mock_response(
        self,
        system_prompt: str,
        user_prompt: str,
        json_mode: bool,
    ) -> str:
        lower_system = system_prompt.lower()

        if "planner" in lower_system:
            return self._mock_planner(user_prompt)

        if "reasoner" in lower_system:
            return self._mock_reasoner(user_prompt)

        if "critic" in lower_system:
            return self._mock_critic(user_prompt)

        if "verifier" in lower_system:
            return self._mock_verifier(user_prompt)

        if "synthes" in lower_system or "final answer" in lower_system:
            return self._mock_synthesis(user_prompt)

        return f"Demo response for: {user_prompt[:500]}"

    def _extract_query(self, text: str) -> str:
        # Handle both "Query: ..." and the final synthesis prompt's
        # "Original user query: ..." format without consuming the rest of the prompt.
        match = re.search(
            r"(?:original user query|query|question)\s*:\s*(.+?)(?:\n\n|\n[A-Z][A-Za-z ]+:|$)",
            text,
            re.I | re.S,
        )
        return match.group(1).strip() if match else text.strip()

    def _mock_planner(self, prompt: str) -> str:
        query = self._extract_query(prompt)
        return (
            f"1. Identify the main concept in the question.\n"
            f"2. Define the important terms clearly.\n"
            f"3. Break the answer into logical points relevant to: {query[:250]}\n"
            f"4. Give a simple example where useful.\n"
            f"5. Summarize the answer and avoid unsupported claims."
        )

    def _mock_reasoner(self, prompt: str) -> str:
        query = self._extract_query(prompt)
        return (
            f"To answer the query, first identify its central concept: {query[:250]}\n\n"
            "A good response should explain the concept in simple terms, describe its "
            "important components, and connect them to a practical example. The answer "
            "should distinguish facts from assumptions and should end with the key takeaway."
        )

    def _mock_critic(self, prompt: str) -> str:
        return json.dumps(
            {
                "summary": "The candidate responses are generally relevant, but they should avoid vague claims and should include a concrete example.",
                "issues": [
                    "Check that definitions are precise.",
                    "Avoid unsupported numerical claims.",
                    "Make sure the final answer directly addresses the user's wording.",
                ],
                "recommendation": "REVISE",
            }
        )

    def _mock_verifier(self, prompt: str) -> str:
        return json.dumps(
            {
                "correctness": 0.88,
                "relevance": 0.91,
                "completeness": 0.84,
                "consistency": 0.92,
                "clarity": 0.90,
                "confidence": 0.89,
                "issues": [],
                "recommendation": "ACCEPT",
            }
        )

    def _mock_synthesis(self, prompt: str) -> str:
        query = self._extract_query(prompt)
        return (
            f"### Final Answer\n\n"
            f"{query[:250]}\n\n"
            "The cooperative agents agreed on the main explanation and the verifier "
            "found no major consistency problems. The final answer should present the "
            "core idea clearly, organize the important points, and include a practical "
            "example where appropriate.\n\n"
            "**Key takeaway:** combining independent planning, reasoning, criticism, "
            "and verification provides a more structured decision process than relying "
            "on an unchecked single response."
        )


def parse_json_response(text: str) -> dict:
    text = text.strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    match = re.search(r"\{.*\}", text, re.S)
    if match:
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError:
            pass

    raise ValueError("Expected a JSON object from the LLM.")
