import json

from droidpilot.agent.ollama_agent import OllamaAgent
from droidpilot.state.models import DeviceState


def test_ollama_request_uses_configured_model_and_json(monkeypatch):
    captured = {}

    class Response:
        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return False

        def read(self):
            return json.dumps(
                {"message": {"content": '{"type":"tap","target":{"text":"Search"}}'}}
            ).encode()

    def fake_urlopen(request, timeout):
        captured["url"] = request.full_url
        captured["timeout"] = timeout
        captured["payload"] = json.loads(request.data)
        return Response()

    monkeypatch.setattr("droidpilot.agent.ollama_agent.urlopen", fake_urlopen)
    agent = OllamaAgent(url="http://localhost:11434", model="qwen2.5:1.5b")
    action = agent.next_action("tap Search", DeviceState())

    assert captured["url"] == "http://localhost:11434/api/chat"
    assert captured["payload"]["model"] == "qwen2.5:1.5b"
    assert captured["payload"]["format"] == "json"
    assert captured["payload"]["stream"] is False
    assert action.target.text == "Search"


def test_action_builder_preserves_visual_tap_coordinates():
    from droidpilot.agent.action_builder import build_action_from_llm

    action = build_action_from_llm(
        {"type": "tap", "target": {"x": 120, "y": 240}}
    )

    assert action.target.x == 120
    assert action.target.y == 240
