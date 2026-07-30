import json
import re

from loguru import logger

from ai.llm_client import LLMClientError, OpenRouterClient
from ai.prompt_builder import build_messages


class RootCauseAnalyzer:
    """Analyze investigation evidence and determine root cause via LLM."""

    def __init__(self, llm_client: OpenRouterClient | None = None) -> None:
        self.llm_client = llm_client or OpenRouterClient()

    def analyze(self, investigation: dict) -> dict:
        messages = build_messages(investigation)
        raw_response = self.llm_client.chat_completion(messages)
        diagnosis = self._parse_response(raw_response)
        logger.info("Root cause analysis complete: {}", diagnosis.get("root_cause", ""))
        return diagnosis

    def _parse_response(self, raw_response: str) -> dict:
        parsed = self._extract_json(raw_response)

        required_fields = [
            "root_cause",
            "explanation",
            "fix",
            "kubectl_command",
            "prevention_recommendation",
            "confidence",
            "confidence_reasoning",
        ]

        for field in required_fields:
            parsed.setdefault(field, "")

        parsed["confidence"] = self._normalize_confidence(parsed.get("confidence"))
        return parsed

    def _extract_json(self, raw_response: str) -> dict:
        stripped = raw_response.strip()

        try:
            return json.loads(stripped)
        except json.JSONDecodeError:
            pass

        code_block_match = re.search(
            r"```(?:json)?\s*(\{.*?\})\s*```",
            stripped,
            re.DOTALL,
        )
        if code_block_match:
            try:
                return json.loads(code_block_match.group(1))
            except json.JSONDecodeError:
                pass

        json_match = re.search(r"\{.*\}", stripped, re.DOTALL)
        if json_match:
            try:
                return json.loads(json_match.group(0))
            except json.JSONDecodeError as exc:
                raise LLMClientError(f"Failed to parse LLM JSON response: {exc}") from exc

        raise LLMClientError("LLM response did not contain valid JSON")

    def _normalize_confidence(self, value: object) -> int:
        try:
            confidence = int(float(value))
        except (TypeError, ValueError):
            return 50
        return max(0, min(100, confidence))
