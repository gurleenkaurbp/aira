
import json
import logging
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from app.core.config import settings


logger = logging.getLogger(__name__)


class LLMClientError(Exception):
    """Raised when communication with the LLM fails."""


class OllamaLLMClient:
    """Client for generating responses using a local Ollama model."""

    def __init__(
        self,
        base_url: str | None = None,
        model: str | None = None,
        timeout: int | None = None,
    ):
        self.base_url = (
            base_url or settings.OLLAMA_BASE_URL
        ).rstrip("/")

        self.model = model or settings.OLLAMA_CHAT_MODEL
        self.timeout = timeout or settings.OLLAMA_TIMEOUT

    def chat(
        self,
        prompt: str,
        system_prompt: str | None = None,
        temperature: float = 0.2,
        response_format: str | dict[str, Any] | None = None,
    ) -> str:
        """Send a prompt to Ollama and return the generated response."""

        if not prompt or not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        if not 0 <= temperature <= 2:
            raise ValueError("Temperature must be between 0 and 2.")

        messages = []

        if system_prompt:
            messages.append({
                "role": "system",
                "content": system_prompt,
            })

        messages.append({
            "role": "user",
            "content": prompt,
        })

        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": temperature,
            },
        }

        if response_format is not None:
            payload["format"] = response_format

        request = Request(
            url=f"{self.base_url}/api/chat",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        try:
            with urlopen(request, timeout=self.timeout) as response:
                result = json.loads(
                    response.read().decode("utf-8")
                )

        except HTTPError as exc:
            raise LLMClientError(
                f"Ollama returned HTTP {exc.code}: {exc.reason}"
            ) from exc

        except URLError as exc:
            raise LLMClientError(
                f"Could not connect to Ollama: {exc.reason}"
            ) from exc

        except (TimeoutError, OSError) as exc:
            raise LLMClientError(
                f"Ollama communication failed: {exc}"
            ) from exc

        except json.JSONDecodeError as exc:
            raise LLMClientError(
                "Ollama returned invalid JSON."
            ) from exc

        message = result.get("message", {})
        content = message.get("content")

        if not isinstance(content, str) or not content.strip():
            raise LLMClientError(
                "Ollama returned an empty response."
            )

        return content.strip()

    def chat_json(
        self,
        prompt: str,
        system_prompt: str | None = None,
        temperature: float = 0.1,
    ) -> dict[str, Any]:
        """Generate and parse a JSON response from Ollama."""

        response = self.chat(
            prompt=prompt,
            system_prompt=system_prompt,
            temperature=temperature,
            response_format="json",
        )

        try:
            result = json.loads(response)

        except json.JSONDecodeError as exc:
            raise LLMClientError(
                "The model did not return valid JSON."
            ) from exc

        if not isinstance(result, dict):
            raise LLMClientError(
                "The model response must be a JSON object."
            )

        return result
