import json
import httpx
from typing import Any

from app.core.config import settings


class LLMService:
    def __init__(self) -> None:
        self.base_url = settings.ollama_host

    async def classify_ticket(self, description: str) -> dict[str, str]:
        prompt = f"Classify this maintenance ticket description and return JSON only with category and priority:\n{description}\n"
        response = await self._invoke_model("qwen2.5:7b-instruct", prompt)
        return self._parse_json(response)

    async def detect_priority(self, description: str) -> str:
        prompt = f"Classify urgency for this maintenance ticket and return JSON only with priority level:\n{description}\n"
        response = await self._invoke_model("qwen2.5:7b-instruct", prompt)
        parsed = self._parse_json(response)
        return parsed.get("priority", "MEDIUM")

    async def compare_duplicate(self, description: str, candidate_description: str) -> dict[str, Any]:
        prompt = (
            "Compare two maintenance requests and return only JSON:\n"
            f"request_a: {description}\n"
            f"request_b: {candidate_description}\n"
            "Return {same_issue: true/false, confidence: 0-1}."
        )
        response = await self._invoke_model("qwen2.5:7b-instruct", prompt)
        return self._parse_json(response)

    async def _invoke_model(self, model_name: str, prompt: str) -> str:
        async with httpx.AsyncClient(timeout=60) as client:
            response = await client.post(
                f"{self.base_url}/v1/completions",
                json={"model": model_name, "prompt": prompt, "max_tokens": 400, "temperature": 0.1},
            )
            response.raise_for_status()
            data = response.json()
            if choices := data.get("choices"):
                first = choices[0]
                return first.get("text", "")
            return data.get("result", "")

    def classify_ticket_sync(self, description: str) -> dict[str, str]:
        prompt = f"Classify this maintenance ticket description and return JSON only with category and priority:\n{description}\n"
        response = self._invoke_model_sync("qwen2.5:7b-instruct", prompt)
        return self._parse_json(response)

    def detect_priority_sync(self, description: str) -> str:
        prompt = f"Classify urgency for this maintenance ticket and return JSON only with priority level:\n{description}\n"
        response = self._invoke_model_sync("qwen2.5:7b-instruct", prompt)
        parsed = self._parse_json(response)
        return parsed.get("priority", "MEDIUM")

    def compare_duplicate_sync(self, description: str, candidate_description: str) -> dict[str, Any]:
        prompt = (
            "Compare two maintenance requests and return only JSON:\n"
            f"request_a: {description}\n"
            f"request_b: {candidate_description}\n"
            "Return {same_issue: true/false, confidence: 0-1}."
        )
        response = self._invoke_model_sync("qwen2.5:7b-instruct", prompt)
        return self._parse_json(response)

    def _invoke_model_sync(self, model_name: str, prompt: str) -> str:
        with httpx.Client(timeout=60) as client:
            response = client.post(
                f"{self.base_url}/v1/completions",
                json={"model": model_name, "prompt": prompt, "max_tokens": 400, "temperature": 0.1},
            )
            response.raise_for_status()
            data = response.json()
            if choices := data.get("choices"):
                first = choices[0]
                return first.get("text", "")
            return data.get("result", "")

    def _parse_json(self, text: str) -> dict[str, Any]:
        try:
            return json.loads(text.strip())
        except Exception:
            return {}
