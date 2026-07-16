import json
import logging
import re
import httpx
from typing import Any

from app.core.config import settings
from app.metrics import (
    LLM_REQUESTS_TOTAL,
    LLM_REQUEST_DURATION_SECONDS,
    LLM_REQUEST_ERRORS_TOTAL,
)

logger = logging.getLogger(__name__)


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

    async def extract_image_description(self, image_base64: str, filename: str = "") -> str:
        """Extract text and description from an image using vision-capable model."""
        try:
            prompt = f"Analyze this image from a maintenance ticket and extract any visible text, issues, damage, or problems shown. Filename: {filename}\nRespond with a clear, concise description of what you see."
            response = await self._invoke_model("llava:latest", f"<image>\n{prompt}")
            return response.strip() if response else ""
        except Exception:
            logger.warning(f"Failed to extract description from image {filename}, will skip image text extraction")
            return ""

    async def _invoke_model(self, model_name: str, prompt: str) -> str:
        with LLM_REQUEST_DURATION_SECONDS.labels(model=model_name, mode="async").time():
            LLM_REQUESTS_TOTAL.labels(model=model_name, mode="async", status="started").inc()
            try:
                async with httpx.AsyncClient(timeout=60) as client:
                    response = await client.post(
                        f"{self.base_url}/v1/completions",
                        json={"model": model_name, "prompt": prompt, "max_tokens": 400, "temperature": 0.1},
                    )
                    response.raise_for_status()
                    data = response.json()
                    if choices := data.get("choices"):
                        first = choices[0]
                        text = first.get("text", "")
                    else:
                        text = data.get("result", "")
                    LLM_REQUESTS_TOTAL.labels(model=model_name, mode="async", status="success").inc()
                    return text
            except Exception:
                LLM_REQUEST_ERRORS_TOTAL.labels(model=model_name, mode="async").inc()
                logger.exception("LLM async request failed for model %s", model_name)
                raise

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
        with LLM_REQUEST_DURATION_SECONDS.labels(model=model_name, mode="sync").time():
            LLM_REQUESTS_TOTAL.labels(model=model_name, mode="sync", status="started").inc()
            try:
                with httpx.Client(timeout=60) as client:
                    response = client.post(
                        f"{self.base_url}/v1/completions",
                        json={"model": model_name, "prompt": prompt, "max_tokens": 400, "temperature": 0.1},
                    )
                    response.raise_for_status()
                    data = response.json()
                    if choices := data.get("choices"):
                        first = choices[0]
                        text = first.get("text", "")
                    else:
                        text = data.get("result", "")
                    LLM_REQUESTS_TOTAL.labels(model=model_name, mode="sync", status="success").inc()
                    return text
            except Exception:
                LLM_REQUEST_ERRORS_TOTAL.labels(model=model_name, mode="sync").inc()
                logger.exception("LLM sync request failed for model %s", model_name)
                raise

    def _extract_json_block(self, text: str) -> str:
        match = re.search(r"\{[\s\S]*\}", text)
        return match.group(0) if match else text

    def _extract_field(self, text: str, field: str, default: str) -> str:
        pattern = re.compile(rf'"?{field}"?\s*[:=]\s*"?([^"\n,}}]+)"?', re.IGNORECASE)
        match = pattern.search(text)
        return match.group(1).strip() if match else default

    def _parse_json(self, text: str) -> dict[str, Any]:
        cleaned = text.strip()
        if not cleaned:
            return {}

        try:
            return json.loads(cleaned)
        except Exception:
            try:
                return json.loads(self._extract_json_block(cleaned))
            except Exception:
                return {}
