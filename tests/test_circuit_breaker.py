import pytest

from droidpilot.agent.circuit_breaker import CircuitBreakerAgent, CircuitOpenError
from droidpilot.state.models import DeviceState


class StubAgent:
    def __init__(self, result=None, error=None):
        self.result = result
        self.error = error
        self.calls = 0
        self.last_call = None

    def next_action(self, goal, state, history=None):
        self.calls += 1
        self.last_call = (goal, state, history)
        if self.error is not None:
            raise self.error
        return self.result


def test_falls_back_immediately_and_keeps_using_fallback():
    primary = StubAgent(error=RuntimeError("primary unavailable"))
    fallback = StubAgent(result={"type": "done"})
    agent = CircuitBreakerAgent(primary, fallback)
    state = DeviceState()

    assert agent.next_action("goal", state) == {"type": "done"}
    assert agent.next_action("goal", state) == {"type": "done"}
    assert agent.next_action("goal", state) == {"type": "done"}

    assert primary.calls == 1
    assert fallback.calls == 3
    assert fallback.last_call == ("goal", state, None)


def test_does_not_retry_primary_after_failure():
    primary = StubAgent(error=RuntimeError("primary unavailable"))
    fallback = StubAgent(result={"type": "fallback"})
    agent = CircuitBreakerAgent(primary, fallback)
    state = DeviceState()

    assert agent.next_action("goal", state) == {"type": "fallback"}
    primary.error = None
    primary.result = {"type": "primary"}
    assert agent.next_action("goal", state) == {"type": "fallback"}
    assert primary.calls == 1
    assert fallback.calls == 2


def test_open_circuit_without_fallback_raises_clear_error():
    primary = StubAgent(error=RuntimeError("primary unavailable"))
    agent = CircuitBreakerAgent(primary)
    state = DeviceState()

    with pytest.raises(RuntimeError, match="primary unavailable"):
        agent.next_action("goal", state)
    with pytest.raises(CircuitOpenError, match="no fallback"):
        agent.next_action("goal", state)
