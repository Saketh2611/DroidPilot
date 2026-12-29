from __future__ import annotations

import json
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from ..agent.action_builder import build_action_from_llm
from ..agent.base import Agent
from ..agent.json_utils import extract_json_object
from ..agent.prompts import SYSTEM_PROMPT, build_user_prompt
from ..config import settings
from ..state.models import DeviceState


class OllamaAgent(Agent):
    """Action planner backed by a locally running Ollama model."""

    def __init__(self, url: str | None = None, model: str | None = None) -> None:
        self.url = (url or settings.ollama_url).rstrip("/")
        self.model = model or settings.ollama_model

    def next_action(
        self,
        goal: str,
        state: DeviceState,
        history: list[dict[str, Any]] | None = None,
    ):
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": build_user_prompt(goal=goal, state=state, history=history),
                },
            ],
            "stream": False,
            "format": "json",
            "think": False,
            "options": {"temperature": 0},
        }
        request = Request(
            f"{self.url}/api/chat",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urlopen(request, timeout=120) as response:
                result = json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(
                f"Ollama request failed ({exc.code}): {detail or exc.reason}"
            ) from exc
        except URLError as exc:
            raise RuntimeError(
                f"Cannot connect to Ollama at {self.url}. Start Ollama and pull {self.model}."
            ) from exc

        content = result.get("message", {}).get("content", "")
        if not content.strip():
            raise ValueError("Ollama returned an empty response")
        return build_action_from_llm(extract_json_object(content))
