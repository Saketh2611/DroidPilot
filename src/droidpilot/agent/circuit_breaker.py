from __future__ import annotations

import threading
from typing import Any

from ..state.models import DeviceState
from ..utils.logging import get_logger
from .base import Agent

logger = get_logger(__name__)


class CircuitOpenError(RuntimeError):
    """Raised when the primary LLM circuit is open and no fallback is available."""


class CircuitBreakerAgent(Agent):
    def __init__(
        self,
        primary: Agent,
        fallback: Agent | None = None,
    ) -> None:
        self.primary = primary
        self.fallback = fallback
        self._primary_failed = False
        self._lock = threading.Lock()

    def next_action(
        self,
        goal: str,
        state: DeviceState,
        history: list[dict[str, Any]] | None = None,
    ) -> Any:
        with self._lock:
            use_fallback = self._primary_failed

        if use_fallback:
            return self._call_fallback(
                goal,
                state,
                history,
                CircuitOpenError("Primary LLM previously failed; fallback is active"),
            )

        try:
            action = self.primary.next_action(goal=goal, state=state, history=history)
        except Exception as primary_error:
            with self._lock:
                self._primary_failed = True
            if self.fallback is None:
                raise
            logger.warning(
                "Primary LLM failed; switching permanently to fallback: %s",
                primary_error,
            )
            return self._call_fallback(goal, state, history, primary_error)

        return action

    def _call_fallback(
        self,
        goal: str,
        state: DeviceState,
        history: list[dict[str, Any]] | None,
        primary_error: Exception,
    ) -> Any:
        if self.fallback is None:
            raise CircuitOpenError(
                "Primary LLM circuit is open and no fallback LLM is configured"
            ) from primary_error

        try:
            return self.fallback.next_action(goal=goal, state=state, history=history)
        except Exception as fallback_error:
            raise RuntimeError(
                "Both primary and fallback LLM agents failed "
                f"(primary: {primary_error}; fallback: {fallback_error})"
            ) from fallback_error
