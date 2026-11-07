from unittest.mock import Mock

from droidpilot import client as client_module
from droidpilot.cli import resolve_app_package
from droidpilot.device.adb import ADBClient


def test_client_uses_configured_device_serial(monkeypatch):
    serial = "192.168.29.64:45621"
    device = Mock()
    constructor_calls = []

    def create_device(*, serial=None):
        constructor_calls.append(serial)
        return device

    monkeypatch.setattr(client_module.settings, "device_id", serial)
    monkeypatch.setattr(client_module, "UIAutomatorDevice", create_device)

    client_module.DroidPilotClient()

    assert constructor_calls == [serial]


def test_client_wraps_gemini_with_groq_fallback_when_configured(monkeypatch):
    from droidpilot.agent.circuit_breaker import CircuitBreakerAgent

    device = Mock()
    monkeypatch.setattr(client_module.settings, "google_api_key", "configured")
    monkeypatch.setattr(client_module.settings, "provider", "gemini")
    monkeypatch.setattr(client_module.settings, "groq_api_key", "configured")
    monkeypatch.setattr(client_module, "UIAutomatorDevice", lambda **kwargs: device)

    client = client_module.DroidPilotClient()

    assert isinstance(client.agent, CircuitBreakerAgent)
    assert isinstance(client.agent.primary, client_module.GeminiAgent)
    assert isinstance(client.agent.fallback, client_module.GroqAgent)


def test_adb_shell_targets_selected_device(monkeypatch):
    run = Mock(return_value=Mock(returncode=0, stdout="ok\n"))
    monkeypatch.setattr("droidpilot.device.adb.subprocess.run", run)

    ADBClient().shell("pm", "list", "packages", serial="192.168.29.64:45621")

    assert run.call_args.args[0] == [
        "adb",
        "-s",
        "192.168.29.64:45621",
        "shell",
        "pm",
        "list",
        "packages",
    ]


def test_app_names_resolve_to_android_tv_packages():
    assert resolve_app_package("Netflix") == "com.netflix.ninja"
    assert resolve_app_package("youtube") == "com.google.android.youtube.tv"
    assert resolve_app_package("com.example.app") == "com.example.app"
