
import json
from unittest.mock import patch, MagicMock

import pytest

from app.ai.llm_client import (
    OllamaLLMClient,
    LLMClientError,
)


def mock_ollama_response(content):
    response = MagicMock()

    response.read.return_value = json.dumps({
        "message": {
            "content": content
        }
    }).encode("utf-8")

    response.__enter__.return_value = response

    return response


def test_chat_returns_model_response():

    client = OllamaLLMClient()

    with patch(
        "app.ai.llm_client.urlopen",
        return_value=mock_ollama_response("Hello from AIRA"),
    ):
        result = client.chat("Explain database connection pooling")

    assert result == "Hello from AIRA"


def test_chat_json_returns_dictionary():

    client = OllamaLLMClient()

    response = '{"root_cause": "Connection pool exhaustion"}'

    with patch(
        "app.ai.llm_client.urlopen",
        return_value=mock_ollama_response(response),
    ):
        result = client.chat_json("Analyse this incident")

    assert result["root_cause"] == "Connection pool exhaustion"


def test_chat_rejects_empty_prompt():

    client = OllamaLLMClient()

    with pytest.raises(ValueError):
        client.chat("")


def test_chat_rejects_invalid_temperature():

    client = OllamaLLMClient()

    with pytest.raises(ValueError):
        client.chat("Hello", temperature=3)


def test_chat_rejects_empty_model_response():

    client = OllamaLLMClient()

    with patch(
        "app.ai.llm_client.urlopen",
        return_value=mock_ollama_response(""),
    ):
        with pytest.raises(LLMClientError):
            client.chat("Hello")


def test_chat_json_rejects_invalid_json():

    client = OllamaLLMClient()

    with patch(
        "app.ai.llm_client.urlopen",
        return_value=mock_ollama_response("Not JSON"),
    ):
        with pytest.raises(LLMClientError):
            client.chat_json("Analyse this incident")
