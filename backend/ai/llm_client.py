import time

import httpx
from loguru import logger

from core.config import settings


class LLMClientError(Exception):
    """Raised when the LLM client fails to get a response."""


class OpenRouterClient:
    """HTTPX client for OpenRouter chat completions."""

    def __init__(
        self,
        api_key: str | None = None,
        model: str | None = None,
        base_url: str | None = None,
        timeout: int | None = None,
        max_retries: int | None = None,
    ) -> None:
        self.api_key = api_key or settings.openrouter_api_key
        self.model = model or settings.openrouter_model or "openai/gpt-4o-mini"
        self.base_url = (base_url or settings.openrouter_base_url).rstrip("/")
        self.timeout = timeout or settings.openrouter_timeout
        self.max_retries = max_retries if max_retries is not None else settings.openrouter_max_retries

    def chat_completion(self, messages: list[dict[str, str]]) -> str:
        if not self.api_key:
            raise LLMClientError(
                "OPENROUTER_API_KEY is not configured. Set it in your environment."
            )

        url = f"{self.base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://ai-kubernetes-agent.local",
            "X-Title": "AI Kubernetes Agent",
        }
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.2,
        }

        last_error = "Unknown error"

        for attempt in range(self.max_retries + 1):
            try:
                logger.info(
                    "Calling OpenRouter model '{}' (attempt {}/{})",
                    self.model,
                    attempt + 1,
                    self.max_retries + 1,
                )

                with httpx.Client(timeout=self.timeout) as client:
                    response = client.post(url, headers=headers, json=payload)

                if response.status_code >= 500:
                    last_error = f"OpenRouter server error: {response.status_code}"
                    logger.warning("{} - retrying", last_error)
                    time.sleep(1 * (attempt + 1))
                    continue

                if response.status_code >= 400:
                    detail = self._safe_error_detail(response)
                    raise LLMClientError(
                        f"OpenRouter request failed ({response.status_code}): {detail}"
                    )

                data = response.json()
                content = (
                    data.get("choices", [{}])[0]
                    .get("message", {})
                    .get("content", "")
                    .strip()
                )

                if not content:
                    raise LLMClientError("OpenRouter returned an empty response")

                logger.info("OpenRouter response received successfully")
                return content

            except httpx.TimeoutException as exc:
                last_error = f"OpenRouter request timed out after {self.timeout}s"
                logger.warning("{}: {}", last_error, exc)
            except httpx.RequestError as exc:
                last_error = f"OpenRouter request error: {exc}"
                logger.warning(last_error)

            if attempt < self.max_retries:
                time.sleep(1 * (attempt + 1))

        raise LLMClientError(last_error)

    def _safe_error_detail(self, response: httpx.Response) -> str:
        try:
            body = response.json()
            return body.get("error", {}).get("message", response.text[:200])
        except Exception:
            return response.text[:200]
