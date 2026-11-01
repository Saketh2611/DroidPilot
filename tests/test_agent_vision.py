from types import SimpleNamespace

from droidpilot.agent.action_builder import build_action_from_llm
from droidpilot.agent.gemini_agent import GeminiAgent
from droidpilot.state.models import DeviceState


def test_gemini_request_includes_latest_screenshot(tmp_path):
    screenshot = tmp_path / "screen.png"
    image_bytes = b"test screenshot bytes"
    screenshot.write_bytes(image_bytes)
    captured = {}

    def generate_content(**kwargs):
        captured.update(kwargs)
        return SimpleNamespace(text='{"type":"tap","target":{"x":120,"y":240}}')

    agent = GeminiAgent.__new__(GeminiAgent)
    agent.api_key = "test-key"
    agent.model = "test-model"
    agent.client = SimpleNamespace(
        models=SimpleNamespace(generate_content=generate_content)
    )
    state = DeviceState(screenshot=str(screenshot))

    action = agent.next_action("tap Search", state)

    image_part = captured["contents"][1]
    assert image_part.inline_data.data == image_bytes
    assert image_part.inline_data.mime_type == "image/png"
    assert action.target.x == 120
    assert action.target.y == 240


def test_action_builder_preserves_visual_tap_coordinates():
    action = build_action_from_llm(
        {"type": "tap", "target": {"x": 120, "y": 240}}
    )

    assert action.target.x == 120
    assert action.target.y == 240
